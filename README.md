# 🎙️ VoiceForge AI

A production-ready Streamlit web application for converting text and documents to lifelike speech using the ElevenLabs Text-to-Speech API.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## ✨ Features

- **🔐 Secure API Key Management** - Load keys from environment variables or enter manually
- **🎤 Dynamic Voice Selection** - Browse and select from premade and cloned ElevenLabs voices
- **📄 Dual Input Methods** - Paste text directly or upload documents (`.txt`, `.pdf`, `.docx`)
- **⚙️ Adjustable Voice Settings** - Fine-tune stability, similarity boost, and model selection
- **🎵 Audio Playback & Download** - Listen to generated audio and download as MP3
- **🌙 Dark Mode UI** - Beautiful, modern interface optimized for dark theme
- **⚠️ Robust Error Handling** - Graceful handling of API errors, quota limits, and file issues

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- An [ElevenLabs](https://elevenlabs.io) account with an API key

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd voiceforge-ai
   ```

2. **Create and activate a virtual environment** (recommended)
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure your API key**

   Create a `.env` file in the project root:
   ```env
   ELEVENLABS_API_KEY=your_api_key_here
   ```

   Or enter the key directly in the application sidebar.

### Running the Application

```bash
streamlit run app.py
```

The application will open in your default browser at `http://localhost:8501`.

## 📖 Usage

1. **Enter your API key** in the sidebar (or set it via environment variable)
2. **Select a voice** from the dynamically loaded dropdown
3. **Adjust voice settings** (stability, similarity boost, model)
4. **Input your text** via:
   - **Paste Text tab**: Type or paste text directly
   - **Upload File tab**: Upload a `.txt`, `.pdf`, or `.docx` file
5. **Click "Generate Audio"** to synthesize speech
6. **Play or download** the generated audio

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `ELEVENLABS_API_KEY` | Your ElevenLabs API key | No (can enter in UI) |

### Voice Settings

| Setting | Range | Description |
|---------|-------|-------------|
| **Stability** | 0.0 - 1.0 | Higher = more consistent, lower = more expressive |
| **Similarity Boost** | 0.0 - 1.0 | Higher = more similar to original voice |
| **Model** | See below | TTS model selection |

### Available Models

| Model ID | Description |
|----------|-------------|
| `eleven_turbo_v2` | Fast, optimized for English (default) |
| `eleven_monolingual_v1` | English only, high quality |
| `eleven_multilingual_v2` | Supports 29 languages |

## 📁 Project Structure

```
voiceforge-ai/
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
├── .env               # Environment variables (create this)
├── .gitignore         # Git ignore rules
└── README.md          # This file
```

## 🔧 Dependencies

- **streamlit** (≥1.28.0) - Web application framework
- **requests** (≥2.31.0) - HTTP client for API calls
- **python-dotenv** (≥1.0.0) - Environment variable management
- **PyPDF2** (≥3.0.0) - PDF text extraction
- **python-docx** (≥1.0.0) - Word document text extraction

## 🛠️ API Reference

### ElevenLabs API Endpoints Used

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/v1/voices` | GET | Fetch available voices |
| `/v1/text-to-speech/{voice_id}` | POST | Generate speech audio |

For complete API documentation, visit [ElevenLabs API Docs](https://docs.elevenlabs.io/).

## ⚠️ Error Handling

The application handles common error scenarios:

- **Invalid API Key** - Clear error message with guidance
- **Quota Exceeded** - Specific notification for usage limits
- **Request Timeout** - Graceful timeout handling (120s limit)
- **Unsupported Files** - Informative messages for unsupported formats
- **Encrypted PDFs** - Detection and user notification

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [ElevenLabs](https://elevenlabs.io) for their powerful Text-to-Speech API
- [Streamlit](https://streamlit.io) for the intuitive web framework

**NOTE** *pydub requires ffmpeg. Install with `sudo apt install ffmpeg`*

---

<p align="center">Built with ❤️ using Streamlit & ElevenLabs API</p>
