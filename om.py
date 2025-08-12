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

def chunk_text(text, max_chars=2500):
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

def extract_content_from_url(url, firecrawl_agent):
    """Extract content from URL using Firecrawl"""
    try:
        # More specific prompt for content extraction
        prompt = f"""
        Use the firecrawl tool to scrape and extract the main article content from this URL: {url}
        
        Focus on:
        - Main article text
        - Key points and insights  
        - Important facts and data
        - Exclude navigation, ads, comments
        
        Return only the clean article content.
        """
        
        response = firecrawl_agent.run(prompt)
        content = response.content if hasattr(response, 'content') else str(response)
        
        # Validate content length
        if len(content.strip()) < 100:
            raise Exception("Content too short - may not have been extracted properly")
            
        return content
        
    except Exception as e:
        logger.error(f"Content extraction failed: {str(e)}")
        raise Exception(f"Failed to extract content from URL: {str(e)}")

def summarize_chunk(chunk, agent, chunk_number, total_chunks):
    """Summarize a single chunk of content with better error handling"""
    if len(chunk.strip()) < 50:
        return None  # Skip very short chunks
    
    prompt = f"""
    This is part {chunk_number} of {total_chunks} from an article.
    
    Content to summarize:
    {chunk[:2000]}
    
    Please provide a clear, conversational summary of the key points.
    Focus on the most important information and insights.
    Keep it under 200 words and make it engaging for a podcast audience.
    """
    
    try:
        response = agent.run(prompt)
        summary = response.content if hasattr(response, 'content') else str(response)
        
        # Validate the summary
        if len(summary.strip()) < 20:
            raise Exception("Summary too short")
            
        return summary
        
    except Exception as e:
        logger.error(f"Error summarizing chunk {chunk_number}: {str(e)}")
        # Return None instead of error message to skip this chunk
        return None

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
    # Set environment variables
    os.environ["GROQ_API_KEY"] = groq_api_key
    os.environ["ELEVENLABS_API_KEY"] = elevenlabs_api_key
    os.environ["ELEVEN_LABS_API_KEY"] = elevenlabs_api_key
    os.environ["FIRECRAWL_API_KEY"] = firecrawl_api_key
    
    with st.spinner("🔄 Processing..."):
        try:
            # Step 1: Create content extraction agent
            content_agent = Agent(
                name="Content Extractor",
                agent_id="content_extractor",
                model=Groq(id="llama3-8b-8192"),
                tools=[FirecrawlTools()],
                description="Extracts web content using Firecrawl",
                instructions=[
                    "You extract content from web pages using firecrawl tools.",
                    "Focus on main article content, not navigation or ads.",
                    "Return clean, readable text.",
                    "Always use the firecrawl tool to scrape content."
                ],
                markdown=False,
                debug_mode=debug_mode
            )
            
            # Step 2: Extract content from URL
            st.info("📥 Extracting content from URL...")
            raw_content = extract_content_from_url(url, content_agent)
            
            if debug_mode:
                st.text_area("Raw Content (Debug)", raw_content[:500] + "...", height=100)
            
            # Step 3: Create summarization agent
            summarizer = Agent(
                name="Content Summarizer",
                agent_id="summarizer",
                model=Groq(id="llama3-8b-8192"),
                description="Summarizes content for podcast creation",
                instructions=[
                    "You are an expert content summarizer for podcasts.",
                    "Create clear, conversational summaries.",
                    "Focus on main points and interesting insights.",
                    "Keep language simple and engaging.",
                    "Make it sound natural when spoken aloud."
                ],
                markdown=False,
                debug_mode=debug_mode
            )
            
            # Step 4: Process content (chunked or whole)
            if use_chunking and len(raw_content) > max_chunk_size:
                st.info("📝 Processing content in chunks...")
                
                chunks = chunk_text(raw_content, max_chunk_size)
                st.success(f"Split into {len(chunks)} chunks")
                
                summaries = []
                progress = st.progress(0)
                
                for i, chunk in enumerate(chunks):
                    with st.status(f"Processing chunk {i+1}/{len(chunks)}"):
                        summary = summarize_chunk(chunk, summarizer, i+1, len(chunks))
                        if summary:  # Only add non-None summaries
                            summaries.append(summary)
                        
                        progress.progress((i+1) / len(chunks))
                
                if not summaries:
                    raise Exception("No content could be processed from any chunks")
                
                combined_content = "\n\n".join(summaries)
                
            else:
                st.info("📝 Processing entire content...")
                # Truncate if too long for single processing
                content_to_process = raw_content[:3000] if len(raw_content) > 3000 else raw_content
                
                summary_response = summarizer.run(f"""
                Summarize this article content for a podcast audience:
                
                {content_to_process}
                
                Create an engaging summary that:
                - Captures the main points and key insights
                - Is conversational and easy to follow when spoken
                - Includes interesting details and facts
                - Is suitable for audio consumption
                - Is around 500-800 words
                """)
                
                combined_content = summary_response.content if hasattr(summary_response, 'content') else str(summary_response)
            
            if debug_mode:
                st.text_area("Combined Content (Debug)", combined_content[:500] + "...", height=100)
            
            # Step 5: Create podcast script
            st.info("📝 Creating podcast script...")
            script_agent = Agent(
                name="Script Writer",
                agent_id="script_writer", 
                model=Groq(id="llama3-8b-8192"),
                description="Creates podcast scripts from content",
                instructions=[
                    "You create engaging podcast scripts for audio.",
                    "Write in a natural, conversational speaking style.",
                    "Structure with intro, main content, and outro.",
                    "Keep sentences clear and not too complex.",
                    "Write only words to be spoken - no sound effects or cues.",
                    "Make it engaging and informative."
                ],
                markdown=False,
                debug_mode=debug_mode
            )
            
            script_prompt = f"""
            Create a podcast script from this content:
            
            {combined_content[:1500]}
            
            Requirements:
            - Write only spoken words (no sound effects or music cues)
            - Start with a brief, engaging intro
            - Present the main content in a conversational way
            - End with a brief, natural conclusion
            - Keep total length under 1000 characters
            - Make it sound natural when spoken aloud
            """
            
            script_response = script_agent.run(script_prompt)
            podcast_script = script_response.content if hasattr(script_response, 'content') else str(script_response)
            
            # Clean the script
            clean_script = re.sub(r'\[.*?\]', '', podcast_script)  # Remove brackets
            clean_script = re.sub(r'\*+', '', clean_script)  # Remove asterisks  
            clean_script = re.sub(r'#+', '', clean_script)  # Remove hashes
            clean_script = clean_script.replace('Host:', '').replace('host:', '')
            clean_script = ' '.join(clean_script.split())  # Normalize whitespace
            clean_script = clean_script[:1000]  # Limit length
            
            if debug_mode:
                st.text_area("Clean Script (Debug)", clean_script, height=100)
            
            # Validate script content
            if "could not be processed" in clean_script.lower() or len(clean_script.strip()) < 100:
                raise Exception("Script contains error messages or is too short - content processing may have failed")
            
            # Step 6: Generate audio
            st.info("🎤 Generating audio...")
            
            audio_agent = Agent(
                name="Audio Generator",
                agent_id="audio_gen",
                model=Groq(id="llama3-8b-8192"),
                tools=[ElevenLabsTools(
                    voice_id="21m00Tcm4TlvDq8ikWAM",  # Rachel voice
                    target_directory="audio_files",
                    api_key=elevenlabs_api_key
                )],
                description="Generates audio from text using ElevenLabs",
                instructions=[
                    "Generate audio from text using text-to-speech.",
                    "Use the text exactly as provided.",
                    "Call the text_to_speech function."
                ],
                markdown=False,
                debug_mode=debug_mode
            )
            
            audio_response: RunResponse = audio_agent.run(f"Convert this text to speech: {clean_script}")
            
            # Step 7: Save and display results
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
            
            if debug_mode:
                import traceback
                st.text_area("Full Error (Debug)", traceback.format_exc(), height=200)
            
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
            elif "content" in str(e).lower():
                st.info("""
                📄 **Content Processing Issue:**
                - Try a different article URL
                - Check if the URL is accessible
                - Enable debug mode to see what content was extracted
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
    - Enable debug mode to see what's happening
    - Try different articles if one fails
    
    **Troubleshooting:**
    - If you get generic error messages, check content extraction
    - If audio fails, verify ElevenLabs API key
    - Use debug mode to see intermediate results
    """)

st.markdown("---")
st.markdown("*Built with Agno framework, Groq, and ElevenLabs*")