import os
from agno.agent import Agent
from agno.models.groq import Groq
from agno.tools.eleven_labs import ElevenLabsTools
from agno.tools.firecrawl import FirecrawlTools
from agno.agent import RunResponse
from agno.utils.audio import write_audio_to_file
from agno.utils.log import logger
import streamlit as st
import uuid
import requests
import re

def chunk_text(text, max_chars=2500):  # Reduced chunk size for better token management
    """Split text into chunks that respect sentence boundaries"""
    sentences = re.split(r'(?<=[.!?])\s+', text)
    chunks = []
    current_chunk = ""
    
    for sentence in sentences:
        if len(current_chunk + sentence) > max_chars and current_chunk:
            chunks.append(current_chunk.strip())
            current_chunk = sentence
        else:
            current_chunk += " " + sentence if current_chunk else sentence
    
    if current_chunk:
        chunks.append(current_chunk.strip())
    
    return chunks

def summarize_chunk(chunk, agent, chunk_number, total_chunks):
    """Summarize a single chunk of content"""
    prompt = f"""
    This is chunk {chunk_number} of {total_chunks} from a blog post.
    
    Extract the key points from this text:
    {chunk[:2000]}
    
    Provide a brief summary focusing on main ideas and important facts.
    Keep it under 200 words and conversational.
    """
    
    try:
        response = agent.run(prompt)
        return response.content if hasattr(response, 'content') else str(response)
    except Exception as e:
        logger.error(f"Error summarizing chunk {chunk_number}: {str(e)}")
        return f"Key points from section {chunk_number} could not be processed."

def test_elevenlabs_connection(api_key):
    """Test ElevenLabs API connection"""
    try:
        headers = {'xi-api-key': api_key}
        response = requests.get('https://api.elevenlabs.io/v1/voices', headers=headers)
        return response.status_code == 200, response.status_code
    except:
        return False, "Connection failed"

st.set_page_config(page_title="Agno Podcast Creator")
st.title("🎙️ AI Podcast Creator by Om Aditya")

st.sidebar.header("🔑 API Configuration")
groq_api_key = st.sidebar.text_input("Groq API Key", type='password')
elevenlabs_api_key = st.sidebar.text_input("ElevenLabs API Key", type='password')
firecrawl_api_key = st.sidebar.text_input("Firecrawl API Key", type='password')

# Test ElevenLabs connection
if elevenlabs_api_key:
    is_connected, status = test_elevenlabs_connection(elevenlabs_api_key)
    if is_connected:
        st.sidebar.success("✅ ElevenLabs API connected")
    else:
        st.sidebar.error(f"❌ ElevenLabs API failed: {status}")

keys_provided = all([groq_api_key, elevenlabs_api_key, firecrawl_api_key])

url = st.text_input("📰 Enter Article URL", placeholder="https://example.com/article")

# Settings
with st.expander("⚙️ Processing Settings"):
    max_chunk_size = st.slider("Chunk Size", 1000, 3000, 2500, 250)
    use_chunking = st.checkbox("Enable Chunking", value=True)
    debug_mode = st.checkbox("Debug Mode", value=False)

generate_button = st.button("🎵 Generate Podcast", disabled=not keys_provided)

if not keys_provided:
    st.warning("⚠️ Please provide all API keys")

if generate_button and url.strip():
    # Set environment variables with multiple naming conventions
    os.environ["GROQ_API_KEY"] = groq_api_key
    os.environ["ELEVENLABS_API_KEY"] = elevenlabs_api_key
    os.environ["ELEVEN_LABS_API_KEY"] = elevenlabs_api_key  # Alternative naming
    os.environ["FIRECRAWL_API_KEY"] = firecrawl_api_key
    
    with st.spinner("🔄 Processing..."):
        try:
            # Step 1: Create content summarization agent
            summarizer = Agent(
                name="Content Summarizer",
                agent_id="summarizer",
                model=Groq(id="llama3-8b-8192"),
                tools=[FirecrawlTools()],
                description="Summarizes web content for podcast creation",
                instructions=[
                    "You are an expert content summarizer.",
                    "Extract key information from web content.",
                    "Create clear, conversational summaries.",
                    "Focus on main points and interesting insights.",
                    "Keep language simple and engaging.",
                    "Avoid technical jargon unless necessary."
                ],
                markdown=False,
                debug_mode=debug_mode
            )
            
            # Step 2: Get and process content
            if use_chunking:
                st.info("📥 Fetching and chunking content...")
                
                # Get content using FirecrawlTools through the agent
                content_response = summarizer.run(f"Get the main content from this URL: {url}")
                content = content_response.content if hasattr(content_response, 'content') else str(content_response)
                
                # Process in chunks
                chunks = chunk_text(content, max_chunk_size)
                st.success(f"Split into {len(chunks)} chunks")
                
                summaries = []
                progress = st.progress(0)
                
                for i, chunk in enumerate(chunks):
                    if len(chunk.strip()) < 50:  # Skip very short chunks
                        continue
                        
                    with st.status(f"Processing chunk {i+1}/{len(chunks)}"):
                        try:
                            summary = summarize_chunk(chunk, summarizer, i+1, len(chunks))
                            summaries.append(summary)
                        except Exception as e:
                            st.warning(f"Chunk {i+1} failed: {str(e)}")
                            summaries.append(f"Section {i+1} content summary unavailable.")
                        
                        progress.progress((i+1) / len(chunks))
                
                # Combine summaries
                combined_content = " ".join(summaries)
                
            else:
                st.info("📥 Processing entire content...")
                content_response = summarizer.run(f"Summarize the main content from {url} for a podcast audience. Keep it conversational and under 1000 words.")
                combined_content = content_response.content if hasattr(content_response, 'content') else str(content_response)
            
            # Step 3: Create podcast script
            st.info("📝 Creating podcast script...")
            script_agent = Agent(
                name="Script Writer",
                agent_id="script_writer", 
                model=Groq(id="llama3-8b-8192"),
                description="Creates podcast scripts from summarized content",
                instructions=[
                    "You are a podcast script writer.",
                    "Create engaging, conversational scripts for audio.",
                    "Write in a natural speaking style.",
                    "Add brief intro and outro.",
                    "Keep sentences clear and not too long.",
                    "Make it sound like friendly conversation.",
                    "Do not add sound effects, music cues, or special formatting.",
                    "Write only the words to be spoken."
                ],
                markdown=False,
                debug_mode=debug_mode
            )
            
            script_prompt = f"""
            Create a podcast script from this content summary:
            
            {combined_content[:2000]}
            
            Requirements:
            - Write only words to be spoken
            - Keep it under 1000 characters
            - Make it conversational and engaging
            - Add brief intro and conclusion
            - No special formatting or sound cues
            """
            
            script_response = script_agent.run(script_prompt)
            podcast_script = script_response.content if hasattr(script_response, 'content') else str(script_response)
            
            # Clean script
            clean_script = re.sub(r'\[.*?\]', '', podcast_script)  # Remove brackets
            clean_script = re.sub(r'\*+', '', clean_script)  # Remove asterisks
            clean_script = re.sub(r'#+', '', clean_script)  # Remove hashes
            clean_script = clean_script.replace('Host:', '').replace('host:', '')
            clean_script = ' '.join(clean_script.split())  # Normalize whitespace
            clean_script = clean_script[:800]  # Limit length
            
            # Step 4: Generate audio using agno ElevenLabsTools
            st.info("🎤 Generating audio...")
            
            audio_agent = Agent(
                name="Audio Generator",
                agent_id="audio_gen",
                model=Groq(id="llama3-8b-8192"),
                tools=[ElevenLabsTools(
                    voice_id="21m00Tcm4TlvDq8ikWAM",  # Rachel voice
                    target_directory="audio_files",
                    api_key=elevenlabs_api_key  # Explicitly pass API key
                )],
                description="Generates audio from text using ElevenLabs",
                instructions=[
                    "You generate audio from text using text-to-speech.",
                    "Use the text_to_speech function to convert text to audio.",
                    "Do not modify the text - use it exactly as provided.",
                    "Call text_to_speech with the given text."
                ],
                markdown=False,
                debug_mode=debug_mode
            )
            
            # Generate audio
            audio_response: RunResponse = audio_agent.run(f"Use text_to_speech to convert this to audio: {clean_script}")
            
            # Step 5: Save and display results
            save_dir = "audio_files"
            os.makedirs(save_dir, exist_ok=True)
            
            if audio_response.audio and len(audio_response.audio) > 0:
                filename = f"{save_dir}/podcast_{uuid.uuid4().hex[:8]}.wav"
                write_audio_to_file(
                    audio=audio_response.audio[0].base64_audio,
                    filename=filename
                )
                
                st.success("🎉 Podcast created successfully!")
                
                # Show script
                with st.expander("📄 Generated Script"):
                    st.text_area("Script", clean_script, height=150, disabled=True)
                
                # Audio player
                with open(filename, "rb") as f:
                    audio_bytes = f.read()
                
                st.audio(audio_bytes, format="audio/wav")
                
                # Download button
                st.download_button(
                    label="⬇️ Download Podcast",
                    data=audio_bytes,
                    file_name=f"podcast_{uuid.uuid4().hex[:8]}.wav",
                    mime="audio/wav"
                )
                
                st.info(f"📊 Script length: {len(clean_script)} characters")
                
            else:
                st.error("❌ Audio generation failed")
                
                # Still show the script
                with st.expander("📄 Generated Script (Audio failed)"):
                    st.text_area("Script", clean_script, height=150)
                
                st.info("💡 The script was created but audio generation failed. Check your ElevenLabs API key.")
                
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            
            if "rate_limit_exceeded" in str(e):
                st.info("""
                🚨 **Rate limit exceeded!**
                - Try reducing chunk size
                - Use a shorter article
                - Wait a few minutes and try again
                """)
            elif "ELEVEN_LABS_API_KEY" in str(e):
                st.info("""
                🔑 **ElevenLabs API Key Issue:**
                - Verify your API key is correct
                - Check it has sufficient credits
                - Make sure there are no extra spaces
                """)

elif generate_button:
    st.warning("⚠️ Please enter a URL")

# Help section
with st.expander("❓ Help & Tips"):
    st.markdown("""
    **Getting Started:**
    1. Get API keys from:
       - Groq: https://console.groq.com/
       - ElevenLabs: https://elevenlabs.io/
       - Firecrawl: https://firecrawl.dev/
    
    **Best practices:**
    - Start with shorter articles (< 2000 words)
    - Enable chunking for longer content
    - Use debug mode to see what's happening
    
    **Troubleshooting:**
    - If audio fails, check your ElevenLabs API key
    - If you get token limits, reduce chunk size
    - Try different articles if one fails
    """)

st.markdown("---")
st.markdown("*Built with Agno framework, Groq, and ElevenLabs*")