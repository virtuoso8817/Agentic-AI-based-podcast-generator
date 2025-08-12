# 🎙️ AI Podcast Creator

A powerful Streamlit application that transforms blog posts and articles into engaging audio podcasts using AI agents. This project leverages Groq's fast LLM inference, ElevenLabs' high-quality text-to-speech, and Firecrawl's web scraping capabilities.

![AI Podcast Creator](https://img.shields.io/badge/AI-Podcast%20Creator-blue?style=for-the-badge&logo=microphone)
![Python](https://img.shields.io/badge/Python-3.8+-blue?style=flat-square&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.0+-red?style=flat-square&logo=streamlit)
![Groq](https://img.shields.io/badge/Groq-LLM-green?style=flat-square)
![ElevenLabs](https://img.shields.io/badge/ElevenLabs-TTS-purple?style=flat-square)

## ✨ Features

- **🌐 Smart Web Scraping**: Automatically extracts and processes content from any blog URL
- **🧠 AI-Powered Summarization**: Uses Groq's Llama3 models for intelligent content processing
- **📝 Script Generation**: Creates natural, conversational podcast scripts
- **🎤 High-Quality Audio**: Generates professional audio using ElevenLabs TTS
- **⚙️ Intelligent Chunking**: Handles long articles by breaking them into manageable pieces
- **🎛️ Customizable Settings**: Adjust chunk sizes, enable debug mode, and more
- **📱 User-Friendly Interface**: Clean, intuitive Streamlit web interface
- **⬇️ Easy Download**: Generated podcasts available as downloadable WAV files

## 🖼️ Application Screenshots

### Landing Page
![Landing Page](docs/images/landingpage.jpeg)
*Clean and intuitive interface with API key configuration and settings*

### Processing Page
![Processing](docs/images/processingpage.jpeg)
*Real-time progress tracking during content processing and script generation*


## 🚀 Quick Start

### Prerequisites

You'll need API keys from these services:

1. **🔥 Groq API** (FREE tier available!)
   - Sign up at [Groq Console](https://console.groq.com/)
   - Fast inference with generous free limits

2. **🎵 ElevenLabs API** 
   - Sign up at [ElevenLabs](https://elevenlabs.io/)
   - Free tier includes monthly character limits

3. **🕸️ Firecrawl API**
   - Sign up at [Firecrawl](https://firecrawl.dev/)
   - Web scraping made simple

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/your-username/ai-podcast-creator.git
   cd ai-podcast-creator
   ```

2. **Create virtual environment**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # Linux/Mac
   # or
   .venv\Scripts\activate     # Windows
   ```

3. **Install dependencies**:
   ```bash
   pip install streamlit agno requests
   ```

### Running the App

```bash
streamlit run comp.py
```

Your browser will open to `http://localhost:8501`

## 🎯 How It Works

### Step 1: Configure Your API Keys
Enter your API keys in the sidebar:
- **Groq API Key**: For AI text processing and summarization
- **ElevenLabs API Key**: For converting text to high-quality speech
- **Firecrawl API Key**: For extracting content from web pages

### Step 2: Customize Settings (Optional)
Fine-tune processing options:
- **Chunk Size**: Adjust for longer articles (1000-3000 characters)
- **Enable Chunking**: For handling large articles efficiently
- **Debug Mode**: See detailed processing logs and troubleshoot issues

### Step 3: Generate Your Podcast
1. Paste your article URL in the input field
2. Click "🎵 Generate Podcast" 
3. Watch the real-time progress as the AI:
   - Scrapes and extracts content
   - Summarizes key points
   - Creates a conversational script
   - Generates high-quality audio
4. Listen to your generated podcast!

### Step 4: Download & Share
- 🎧 **Listen**: Built-in audio player for immediate playback
- 📄 **Review**: Generated script preview to see what was created
- ⬇️ **Download**: High-quality WAV file for sharing or editing
- 📊 **Stats**: Script length and processing information

## 🏗️ Project Structure

```
ai-podcast-creator/
├── 📄 comp.py                 # Main Streamlit application
├── 📁 audio_files/            # Generated podcast files
├── 📁 .venv/                  # Virtual environment
├── 📁 docs/                   # Documentation and images
│   └── 📁 images/             # Screenshot images
├── 📄 requirements.txt        # Python dependencies
└── 📄 README.md              # This file
```

## ⚙️ Technical Details

### AI Models Used
- **Text Processing**: Groq Llama3-8B-8192 (Ultra-fast inference)
- **Content Extraction**: Firecrawl API
- **Voice Synthesis**: ElevenLabs "Rachel" voice (customizable)

### Key Features

#### 🧩 Intelligent Chunking
- Automatically breaks long articles into digestible chunks
- Respects sentence boundaries for better context
- Configurable chunk sizes (1000-3000 characters)
- Progress tracking for each processing step

#### 🎯 Multi-Agent Architecture
- **Content Summarizer**: Extracts key information from web content
- **Script Writer**: Creates conversational, podcast-ready scripts
- **Audio Generator**: Handles text-to-speech conversion with ElevenLabs

#### 🔧 Smart Error Handling
- Graceful failure recovery for robust operation
- Detailed error messages with helpful suggestions
- API connection testing and validation
- Rate limit detection with guidance

## 💰 Cost Information

### Free Tier Capabilities
- **Groq**: Very generous free tier (600 requests/minute)
- **ElevenLabs**: 10,000 characters/month free
- **Firecrawl**: Check current free tier limits

### Typical Usage Costs
| Article Length | Est. Total Cost |
|----------------|-----------------|
| Short (500 words) | ~$0.10 |
| Medium (1500 words) | ~$0.30 |
| Long (3000 words) | ~$0.60 |

*Perfect for testing and small-scale usage with free tiers!*

## 🛠️ Customization

### Voice Options
You can change the voice by modifying the voice ID in `comp.py`:
```python
ElevenLabsTools(
    voice_id="21m00Tcm4TlvDq8ikWAM",  # Rachel (default)
    # voice_id="EXAVITQu4vr4xnSDxMaL",  # Bella
    # voice_id="ErXwobaYiN019PkySvjV",  # Antoni
)
```

### Processing Settings
- **Chunk Size**: 1000-3000 characters (adjust based on article length)
- **Chunking**: Enable for articles longer than 2000 words
- **Debug Mode**: Enable to see detailed processing information

## 🐛 Troubleshooting

### Common Issues & Solutions

#### ❌ "Rate limit exceeded"
- Reduce chunk size in settings (try 1500-2000 characters)
- Wait a few minutes between requests
- Try shorter articles initially

#### ❌ "ElevenLabs API failed"
- Verify API key is correct (check for extra spaces)
- Ensure your ElevenLabs account has sufficient credits
- Test connection using the built-in API tester

#### ❌ "Audio generation failed"
- Check ElevenLabs API key and account credits
- Try reducing script length by using smaller chunk sizes
- Verify internet connection is stable

#### ❌ "Content extraction failed"
- Ensure the URL is accessible and contains readable content
- Try different article URLs to test
- Verify Firecrawl API key is valid

### Debug Mode
Enable debug mode in the settings to see:
- Detailed processing steps and API calls
- Token usage and response information
- Error stack traces for troubleshooting
- Processing time for each component

## 📦 Dependencies

```bash
# Core dependencies
streamlit>=1.28.0
agno>=0.1.0
requests>=2.31.0

# Install with:
pip install streamlit agno requests
```

## 🤝 Contributing

We welcome contributions! To get started:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes and test thoroughly
4. Submit a pull request with a clear description

## 🔒 Privacy & Security

- API keys are stored only in your browser session
- No data is permanently stored on external servers
- Content is processed through secure, encrypted APIs
- Generated audio files are stored locally on your machine

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **[Agno Framework](https://github.com/agno-ai/agno)** - AI agent orchestration
- **[Groq](https://groq.com/)** - Ultra-fast LLM inference
- **[ElevenLabs](https://elevenlabs.io/)** - High-quality text-to-speech
- **[Firecrawl](https://firecrawl.dev/)** - Reliable web scraping
- **[Streamlit](https://streamlit.io/)** - Rapid web app development

---

<div align="center">

**Made with ❤️ by Om Aditya**

*Transform any article into an engaging podcast in minutes!*

[![GitHub](https://img.shields.io/badge/GitHub-100000?style=for-the-badge&logo=github&logoColor=white)](https://github.com/your-username)
[![Twitter](https://img.shields.io/badge/Twitter-1DA1F2?style=for-the-badge&logo=twitter&logoColor=white)](https://twitter.com/yourusername)

</div>
