"""
VoiceForge AI - ElevenLabs Text-to-Speech Client.

A production-ready Streamlit web application for converting text and documents
to lifelike speech using the ElevenLabs Text-to-Speech API.

Features:
    - Secure API key management via environment variables or manual input
    - Dynamic voice selection from ElevenLabs voice library
    - Text input via paste or file upload (.txt, .pdf, .docx)
    - Adjustable voice settings (stability, similarity boost, model)
    - Audio playback and MP3 download
    - Dark mode optimized UI
    - Robust error handling for API and file operations
    - Deep Dive Podcast Mode: Convert text into a conversational dialogue
      between two AI hosts using OpenAI for script generation

Usage:
    Run the application with Streamlit:
        $ streamlit run app.py

Environment Variables:
    ELEVENLABS_API_KEY: Optional. Your ElevenLabs API key for authentication.
    OPENAI_API_KEY: Optional. Your OpenAI API key for podcast script generation.

Example:
    $ export ELEVENLABS_API_KEY="your_api_key_here"
    $ export OPENAI_API_KEY="your_openai_key_here"
    $ streamlit run app.py
"""

import os
import io
import json
import streamlit as st
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- Page Configuration ---
st.set_page_config(
    page_title="VoiceForge AI",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS for Dark Mode Aesthetics ---
st.markdown("""
<style>
    /* Main header styling */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 3.5rem;
        font-weight: 800;
        text-align: center;
        margin-bottom: 0;
    }
    
    .sub-header {
        text-align: center;
        color: #a0aec0;
        font-size: 1.2rem;
        margin-top: -10px;
        margin-bottom: 2rem;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
        width: 100%;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
    }
    
    /* Download button styling */
    .stDownloadButton > button {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
        width: 100%;
    }
    
    .stDownloadButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 20px rgba(56, 239, 125, 0.3);
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background-color: #1a1a2e;
    }
    
    /* Text area styling */
    .stTextArea textarea {
        border-radius: 10px;
        border: 2px solid #333;
        background-color: #1a1a2e;
    }
    
    /* Audio player styling */
    .stAudio {
        border-radius: 10px;
        overflow: hidden;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background-color: #1a1a2e;
        border-radius: 10px;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        padding: 10px 20px;
    }
    
    /* Success/Error boxes */
    .success-box {
        background: linear-gradient(135deg, rgba(17, 153, 142, 0.2) 0%, rgba(56, 239, 125, 0.2) 100%);
        border-left: 4px solid #38ef7d;
        padding: 1rem;
        border-radius: 0 10px 10px 0;
        margin: 1rem 0;
    }
    
    .error-box {
        background: linear-gradient(135deg, rgba(255, 107, 107, 0.2) 0%, rgba(255, 142, 83, 0.2) 100%);
        border-left: 4px solid #ff6b6b;
        padding: 1rem;
        border-radius: 0 10px 10px 0;
        margin: 1rem 0;
    }
    
    /* Info cards */
    .info-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border-radius: 15px;
        padding: 1.5rem;
        border: 1px solid #333;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


# --- Helper Functions ---

def extract_text_from_file(uploaded_file) -> str:
    """Extract raw text from an uploaded file based on its extension.

    Supports extraction from plain text, PDF, and Word document files.
    Displays appropriate error messages in the Streamlit UI for unsupported
    formats or extraction failures.

    Args:
        uploaded_file: A Streamlit UploadedFile object containing the file
            data and metadata. Must have a 'name' attribute with file extension.

    Returns:
        The extracted text content as a string. Returns an empty string if
        extraction fails or the file format is unsupported.

    Raises:
        No exceptions raised directly; errors are displayed via st.error()
        and an empty string is returned.

    Supported formats:
        - .txt: Plain text files (UTF-8 encoding)
        - .pdf: PDF documents (requires PyPDF2)
        - .docx: Word documents (requires python-docx)
    """
    file_extension = uploaded_file.name.split('.')[-1].lower()
    
    if file_extension == 'txt':
        return uploaded_file.read().decode('utf-8')
    
    elif file_extension == 'pdf':
        try:
            from PyPDF2 import PdfReader
            pdf_reader = PdfReader(uploaded_file)
            text_content = []
            
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_content.append(page_text)
            
            if not text_content:
                st.error("⚠️ Could not extract text from PDF. The file may be encrypted or contain only images.")
                return ""
            
            return '\n'.join(text_content)
            
        except Exception as e:
            st.error(f"⚠️ Error reading PDF: {str(e)}. The file may be encrypted or corrupted.")
            return ""
    
    elif file_extension == 'docx':
        try:
            from docx import Document
            doc = Document(uploaded_file)
            text_content = [paragraph.text for paragraph in doc.paragraphs if paragraph.text.strip()]
            return '\n'.join(text_content)
            
        except Exception as e:
            st.error(f"⚠️ Error reading DOCX file: {str(e)}")
            return ""
    
    else:
        st.error(f"⚠️ Unsupported file format: .{file_extension}")
        return ""


def fetch_voices(api_key: str) -> list:
    """Fetch available voices from the ElevenLabs API.

    Makes an authenticated GET request to the ElevenLabs voices endpoint
    to retrieve all available voices for the account.

    Args:
        api_key: The ElevenLabs API key for authentication. Must be a valid
            key starting with 'xi-'.

    Returns:
        A list of dictionaries, each containing:
            - voice_id (str): Unique identifier for the voice
            - name (str): Display name of the voice
            - category (str): Voice category ('premade' or 'cloned')

        Returns an empty list if the request fails or no voices are found.

    Raises:
        No exceptions raised directly; errors are displayed via st.error()
        and an empty list is returned.

    Example:
        >>> voices = fetch_voices("xi-your-api-key")
        >>> for voice in voices:
        ...     print(f"{voice['name']} ({voice['category']})")
    """
    url = "https://api.elevenlabs.io/v1/voices"
    headers = {
        "Accept": "application/json",
        "xi-api-key": api_key
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        voices = []
        for voice in data.get('voices', []):
            voices.append({
                'voice_id': voice.get('voice_id'),
                'name': voice.get('name'),
                'category': voice.get('category', 'unknown')
            })
        
        return voices
    
    except requests.exceptions.RequestException as e:
        st.error(f"⚠️ Failed to fetch voices: {str(e)}")
        return []


def generate_speech(
    api_key: str,
    voice_id: str,
    text: str,
    model_id: str,
    stability: float,
    similarity_boost: float
) -> tuple:
    """Generate speech audio using the ElevenLabs Text-to-Speech API.

    Sends a text-to-speech request to ElevenLabs with the specified voice
    and settings, returning the generated audio as bytes.

    Args:
        api_key: The ElevenLabs API key for authentication.
        voice_id: The unique identifier of the voice to use for synthesis.
        text: The text content to convert to speech.
        model_id: The TTS model to use. Options include:
            - 'eleven_turbo_v2': Fast, optimized for English
            - 'eleven_monolingual_v1': English only, high quality
            - 'eleven_multilingual_v2': Supports 29 languages
        stability: Voice stability value between 0.0 and 1.0. Higher values
            produce more consistent output; lower values add expressiveness.
        similarity_boost: Similarity enhancement value between 0.0 and 1.0.
            Higher values make the voice sound more like the original.

    Returns:
        A tuple of (audio_bytes, error_message):
            - On success: (bytes, None) where bytes is the MP3 audio data
            - On failure: (None, str) where str describes the error

    Raises:
        No exceptions raised directly; all errors are returned in the tuple.

    Example:
        >>> audio, error = generate_speech(
        ...     api_key="xi-your-key",
        ...     voice_id="21m00Tcm4TlvDq8ikWAM",
        ...     text="Hello, world!",
        ...     model_id="eleven_turbo_v2",
        ...     stability=0.5,
        ...     similarity_boost=0.75
        ... )
        >>> if audio:
        ...     with open("output.mp3", "wb") as f:
        ...         f.write(audio)
    """
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": api_key
    }
    
    payload = {
        "text": text,
        "model_id": model_id,
        "voice_settings": {
            "stability": stability,
            "similarity_boost": similarity_boost
        }
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=120)
        
        if response.status_code == 200:
            return response.content, None
        else:
            # Parse error response
            try:
                error_data = response.json()
                error_detail = error_data.get('detail', {})
                
                if isinstance(error_detail, dict):
                    error_message = error_detail.get('message', str(error_data))
                    error_status = error_detail.get('status', 'error')
                    
                    # Handle quota exceeded specifically
                    if 'quota' in error_message.lower() or response.status_code == 429:
                        return None, f"🚫 **Quota Exceeded**: {error_message}"
                    
                    return None, f"❌ **API Error ({error_status})**: {error_message}"
                else:
                    return None, f"❌ **API Error**: {error_detail}"
                    
            except ValueError:
                return None, f"❌ **HTTP Error {response.status_code}**: {response.text}"
    
    except requests.exceptions.Timeout:
        return None, "⏱️ **Request Timeout**: The API took too long to respond. Please try again."
    except requests.exceptions.RequestException as e:
        return None, f"🔌 **Connection Error**: {str(e)}"


# --- Podcast Functions ---

def generate_podcast_script(text: str, api_key: str, max_chars: int = 50000) -> tuple:
    """Generate a podcast script from source text using OpenAI GPT-4o.

    Converts the provided text into an engaging, natural dialogue between 
    two podcast hosts (Host A and Host B) using the OpenAI API.

    Args:
        text: The source text content to convert into a podcast script.
        api_key: The OpenAI API key for authentication.
        max_chars: Maximum characters to process. Text will be truncated 
            if it exceeds this limit. Defaults to 50,000.

    Returns:
        A tuple of (script_json, error_message):
            - On success: (list[dict], None) where each dict has 
              'speaker' ('Host A' or 'Host B') and 'text' keys
            - On failure: (None, str) where str describes the error

    Example:
        >>> script, error = generate_podcast_script(
        ...     text="Climate change is affecting...",
        ...     api_key="sk-your-key"
        ... )
        >>> if script:
        ...     for line in script:
        ...         print(f"{line['speaker']}: {line['text']}")
    """
    try:
        from openai import OpenAI
    except ImportError:
        return None, "❌ **Missing Dependency**: Please install openai (`pip install openai`)"

    # Truncate text if too long
    truncated = False
    if len(text) > max_chars:
        text = text[:max_chars]
        truncated = True

    system_prompt = """You are an expert podcast producer. Convert the provided source text into an engaging, natural dialogue between two hosts (Host A and Host B). 

Guidelines:
- Use short, conversational sentences
- Include natural filler words (like 'hmm', 'exactly', 'wow', 'right', 'you know')
- Have the hosts summarize and discuss the key points of the text
- Make it sound like a genuine conversation with reactions and follow-ups
- Aim for about 10-20 exchanges total
- Start with a brief intro and end with a wrap-up

Return the output as a valid JSON list of objects, where each object has:
- 'speaker': either 'Host A' or 'Host B'
- 'text': the dialogue line

Example format:
[
  {"speaker": "Host A", "text": "Welcome back to the show! Today we're diving into something really interesting."},
  {"speaker": "Host B", "text": "Oh yeah, this one's fascinating. So basically..."}
]

Return ONLY the JSON array, no other text or markdown formatting."""

    try:
        client = OpenAI(api_key=api_key)
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Convert this source material into a podcast dialogue:\n\n{text}"}
            ],
            temperature=0.8,
            max_tokens=4000
        )
        
        content = response.choices[0].message.content.strip()
        
        # Clean up potential markdown code blocks
        if content.startswith("```"):
            lines = content.split("\n")
            content = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])
        
        script = json.loads(content)
        
        # Validate structure
        if not isinstance(script, list):
            return None, "❌ **Parse Error**: OpenAI did not return a valid script format."
        
        for item in script:
            if not isinstance(item, dict) or 'speaker' not in item or 'text' not in item:
                return None, "❌ **Parse Error**: Script items missing required 'speaker' or 'text' fields."
        
        if truncated:
            st.warning(f"⚠️ Input text was truncated to {max_chars:,} characters for processing.")
        
        return script, None
        
    except json.JSONDecodeError as e:
        return None, f"❌ **JSON Parse Error**: Could not parse script from OpenAI response. {str(e)}"
    except Exception as e:
        error_str = str(e).lower()
        if "api key" in error_str or "authentication" in error_str:
            return None, "🔑 **Invalid API Key**: Please check your OpenAI API key."
        elif "rate limit" in error_str or "429" in str(e):
            return None, "⏳ **Rate Limited**: OpenAI rate limit reached. Please wait a moment and try again."
        elif "quota" in error_str:
            return None, "🚫 **Quota Exceeded**: Your OpenAI quota has been exceeded."
        else:
            return None, f"❌ **OpenAI Error**: {str(e)}"


def synthesize_podcast_audio(
    script_json: list,
    voice_id_1: str,
    voice_id_2: str,
    elevenlabs_key: str,
    model_id: str,
    stability: float,
    similarity_boost: float
) -> tuple:
    """Synthesize audio for each line of a podcast script.

    Iterates through the script JSON and generates audio for each dialogue 
    line, using different voices for Host A and Host B.

    Args:
        script_json: List of script dictionaries, each with 'speaker' and 'text'.
        voice_id_1: ElevenLabs voice ID to use for Host A.
        voice_id_2: ElevenLabs voice ID to use for Host B.
        elevenlabs_key: The ElevenLabs API key for authentication.
        model_id: The TTS model to use for synthesis.
        stability: Voice stability value between 0.0 and 1.0.
        similarity_boost: Similarity enhancement value between 0.0 and 1.0.

    Returns:
        A tuple of (audio_segments, error_message):
            - On success: (list[io.BytesIO], None) - list of audio segments
            - On failure: (None, str) describing the error

    Side Effects:
        - Displays a Streamlit progress bar during synthesis
        - Makes HTTP requests to ElevenLabs API for each script line
    """
    audio_segments = []
    total_lines = len(script_json)
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for idx, line in enumerate(script_json):
        speaker = line.get('speaker', 'Host A')
        text = line.get('text', '')
        
        # Select voice based on speaker
        voice_id = voice_id_1 if speaker == "Host A" else voice_id_2
        
        status_text.text(f"🎙️ Synthesizing line {idx + 1} of {total_lines}... ({speaker})")
        
        audio_bytes, error = generate_speech(
            api_key=elevenlabs_key,
            voice_id=voice_id,
            text=text,
            model_id=model_id,
            stability=stability,
            similarity_boost=similarity_boost
        )
        
        if error:
            progress_bar.empty()
            status_text.empty()
            return None, f"Error on line {idx + 1} ({speaker}): {error}"
        
        audio_segments.append(io.BytesIO(audio_bytes))
        progress_bar.progress((idx + 1) / total_lines)
    
    progress_bar.empty()
    status_text.empty()
    
    return audio_segments, None


def stitch_audio_segments(audio_segments: list) -> tuple:
    """Stitch multiple audio segments into a single MP3 file.

    Uses pydub to concatenate all audio segments in order, producing
    a single continuous audio track.

    Args:
        audio_segments: List of io.BytesIO objects containing MP3 audio data.

    Returns:
        A tuple of (audio_bytes, error_message):
            - On success: (bytes, None) - the final stitched MP3
            - On failure: (None, str) describing the error

    Note:
        Requires ffmpeg or libav to be installed on the system for pydub
        to function. Will return an error if these dependencies are missing.
    """
    try:
        from pydub import AudioSegment
    except ImportError:
        return None, "❌ **Missing Dependency**: Please install pydub (`pip install pydub`)"
    
    try:
        combined = AudioSegment.empty()
        
        for segment in audio_segments:
            segment.seek(0)  # Reset position to beginning
            audio = AudioSegment.from_mp3(segment)
            combined += audio
        
        # Export to bytes buffer
        output_buffer = io.BytesIO()
        combined.export(output_buffer, format="mp3")
        output_buffer.seek(0)
        
        return output_buffer.read(), None
        
    except Exception as e:
        error_str = str(e).lower()
        if "ffmpeg" in error_str or "couldn't find" in error_str or "decoder" in error_str:
            return None, (
                "🔧 **FFmpeg Required**: pydub needs ffmpeg to process audio. "
                "Install it with: `sudo apt install ffmpeg` (Linux) or `brew install ffmpeg` (Mac)"
            )
        else:
            return None, f"❌ **Audio Processing Error**: {str(e)}"


# --- Main Application ---

def main() -> None:
    """Run the VoiceForge AI Streamlit application.

    This is the main entry point for the application. It sets up the UI layout,
    handles user interactions, and orchestrates the text-to-speech workflow.

    The function performs the following:
        1. Renders the application header and styling
        2. Displays sidebar with API key input, voice selection, and settings
        3. Provides text input via paste or file upload
        4. Handles audio generation requests
        5. Displays audio playback and download options

    Returns:
        None

    Side Effects:
        - Reads from environment variables (ELEVENLABS_API_KEY)
        - Makes HTTP requests to ElevenLabs API
        - Modifies Streamlit session state (st.session_state.audio_bytes)
        - Renders UI elements to the Streamlit page
    """
    # Header
    st.markdown('<h1 class="main-header">🎙️ VoiceForge AI</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Turn any text or document into lifelike speech</p>', unsafe_allow_html=True)
    
    # --- Sidebar: API Key & Settings ---
    with st.sidebar:
        st.markdown("### 🔐 Authentication")
        
        # Check for API key in environment variables
        api_key = os.getenv('ELEVENLABS_API_KEY', '')
        
        if api_key:
            st.success("✅ API key loaded from environment")
            masked_key = f"{api_key[:8]}...{api_key[-4:]}" if len(api_key) > 12 else "***"
            st.caption(f"Key: `{masked_key}`")
        else:
            st.warning("⚠️ No API key found in environment")
            api_key = st.text_input(
                "Enter your ElevenLabs API Key",
                type="password",
                placeholder="xi-xxxxxxxxxxxxxxxx",
                help="Get your API key from https://elevenlabs.io"
            )
        
        st.markdown("---")
        
        # --- Podcast Mode Toggle ---
        st.markdown("### 🎙️ Podcast Mode")
        podcast_mode = st.toggle(
            "Enable Deep Dive Podcast",
            value=False,
            help="Convert your text into a dialogue between two AI hosts"
        )
        
        # OpenAI API Key (for podcast mode)
        openai_key = ""
        if podcast_mode:
            openai_key = os.getenv('OPENAI_API_KEY', '')
            if openai_key:
                st.success("✅ OpenAI key loaded from environment")
                masked_openai = f"{openai_key[:8]}...{openai_key[-4:]}" if len(openai_key) > 12 else "***"
                st.caption(f"Key: `{masked_openai}`")
            else:
                openai_key = st.text_input(
                    "OpenAI API Key",
                    type="password",
                    placeholder="sk-xxxxxxxxxxxxxxxx",
                    help="Required for podcast script generation. Get your API key from https://platform.openai.com"
                )
        
        st.markdown("---")
        
        # --- Voice Selection ---
        st.markdown("### 🎤 Voice Selection")
        
        voices = []
        selected_voice_id = None
        host1_voice_id = None
        host2_voice_id = None
        
        if api_key:
            with st.spinner("Loading voices..."):
                voices = fetch_voices(api_key)
            
            if voices:
                # Create formatted options for dropdown
                voice_options = {
                    f"{v['name']} ({v['category'].title()})": v['voice_id'] 
                    for v in voices
                }
                voice_list = list(voice_options.keys())
                
                if podcast_mode:
                    # Two voice dropdowns for podcast hosts
                    st.caption("Select different voices for each podcast host:")
                    
                    selected_host1 = st.selectbox(
                        "🅰️ Host 1 Voice",
                        options=voice_list,
                        index=0,
                        help="Voice for Host A in the podcast dialogue"
                    )
                    host1_voice_id = voice_options.get(selected_host1)
                    
                    # Default Host 2 to a different voice if available
                    default_host2_idx = min(1, len(voice_list) - 1)
                    selected_host2 = st.selectbox(
                        "🅱️ Host 2 Voice",
                        options=voice_list,
                        index=default_host2_idx,
                        help="Voice for Host B in the podcast dialogue"
                    )
                    host2_voice_id = voice_options.get(selected_host2)
                    
                    if host1_voice_id == host2_voice_id:
                        st.warning("💡 Consider using different voices for each host for a more natural conversation.")
                else:
                    # Single voice dropdown for standard mode
                    selected_voice = st.selectbox(
                        "Choose a voice",
                        options=voice_list,
                        help="Select from premade or cloned voices"
                    )
                    selected_voice_id = voice_options.get(selected_voice)
                
                # Voice count info
                premade_count = len([v for v in voices if v['category'] == 'premade'])
                cloned_count = len([v for v in voices if v['category'] == 'cloned'])
                st.caption(f"📊 {premade_count} premade • {cloned_count} cloned voices")
            else:
                st.info("No voices available. Check your API key.")
        else:
            st.info("Enter your API key to load voices")
        
        st.markdown("---")
        
        # --- Voice Settings ---
        with st.expander("⚙️ Voice Settings", expanded=True):
            stability = st.slider(
                "Stability",
                min_value=0.0,
                max_value=1.0,
                value=0.5,
                step=0.05,
                help="Higher stability makes the voice more consistent but less expressive. Lower values add more variability and emotion."
            )
            
            similarity_boost = st.slider(
                "Similarity Boost",
                min_value=0.0,
                max_value=1.0,
                value=0.75,
                step=0.05,
                help="Higher values make the voice sound more like the original. Lower values may reduce artifacts but sound less similar."
            )
            
            model_id = st.selectbox(
                "Model",
                options=["eleven_turbo_v2", "eleven_monolingual_v1", "eleven_multilingual_v2"],
                index=0,
                help="Turbo v2 is faster and optimized for English. Multilingual v2 supports 29 languages."
            )
        
        st.markdown("---")
        st.markdown("### 📖 About")
        st.caption(
            "VoiceForge AI uses ElevenLabs' state-of-the-art AI to generate "
            "natural-sounding speech. Upload documents or paste text to get started."
        )
    
    # --- Main Content Area ---
    st.markdown("### 📝 Input Your Text")
    
    # Input Tabs
    tab1, tab2 = st.tabs(["✍️ Paste Text", "📁 Upload File"])
    
    input_text = ""
    
    with tab1:
        input_text = st.text_area(
            "Enter your text here",
            height=250,
            placeholder="Type or paste the text you want to convert to speech...",
            label_visibility="collapsed"
        )
        
        if input_text:
            word_count = len(input_text.split())
            char_count = len(input_text)
            st.caption(f"📊 {word_count:,} words • {char_count:,} characters")
    
    with tab2:
        uploaded_file = st.file_uploader(
            "Upload a document",
            type=['txt', 'pdf', 'docx'],
            help="Supported formats: TXT, PDF, DOCX"
        )
        
        if uploaded_file:
            with st.spinner(f"📄 Extracting text from {uploaded_file.name}..."):
                input_text = extract_text_from_file(uploaded_file)
            
            if input_text:
                st.success(f"✅ Successfully extracted text from **{uploaded_file.name}**")
                
                word_count = len(input_text.split())
                char_count = len(input_text)
                st.caption(f"📊 {word_count:,} words • {char_count:,} characters")
                
                with st.expander("👀 Preview extracted text"):
                    st.text(input_text[:2000] + ("..." if len(input_text) > 2000 else ""))
    
    st.markdown("---")
    
    # --- Generation Section ---
    st.markdown("### 🔊 Generate Audio")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Determine if generation is possible based on mode
        if podcast_mode:
            can_generate = api_key and host1_voice_id and host2_voice_id and input_text and openai_key
            button_label = "🎙️ Generate Podcast"
        else:
            can_generate = api_key and selected_voice_id and input_text
            button_label = "🎙️ Generate Audio"
        
        generate_button = st.button(
            button_label,
            disabled=not can_generate,
            use_container_width=True
        )
    
    # Initialize session state for audio and script
    if 'audio_bytes' not in st.session_state:
        st.session_state.audio_bytes = None
    if 'podcast_script' not in st.session_state:
        st.session_state.podcast_script = None
    
    # Handle generation
    if generate_button:
        if not api_key:
            st.error("❌ Please enter your ElevenLabs API key in the sidebar.")
        elif not input_text.strip():
            st.error("❌ Please enter some text or upload a document.")
        elif podcast_mode:
            # --- PODCAST MODE GENERATION ---
            if not openai_key:
                st.error("❌ Please enter your OpenAI API key in the sidebar for podcast mode.")
            elif not host1_voice_id or not host2_voice_id:
                st.error("❌ Please select voices for both podcast hosts.")
            else:
                # Step 1: Generate podcast script
                with st.spinner("🤖 Writing Podcast Script..."):
                    script, script_error = generate_podcast_script(input_text, openai_key)
                
                if script_error:
                    st.session_state.audio_bytes = None
                    st.session_state.podcast_script = None
                    st.markdown(f'<div class="error-box">{script_error}</div>', unsafe_allow_html=True)
                else:
                    st.session_state.podcast_script = script
                    st.success(f"✅ Script generated with {len(script)} dialogue lines!")
                    
                    # Step 2: Synthesize audio for each line
                    with st.spinner("🎙️ Recording Hosts..."):
                        segments, synth_error = synthesize_podcast_audio(
                            script_json=script,
                            voice_id_1=host1_voice_id,
                            voice_id_2=host2_voice_id,
                            elevenlabs_key=api_key,
                            model_id=model_id,
                            stability=stability,
                            similarity_boost=similarity_boost
                        )
                    
                    if synth_error:
                        st.session_state.audio_bytes = None
                        st.markdown(f'<div class="error-box">{synth_error}</div>', unsafe_allow_html=True)
                    else:
                        # Step 3: Stitch audio segments
                        with st.spinner("🎬 Stitching Final Episode..."):
                            final_audio, stitch_error = stitch_audio_segments(segments)
                        
                        if stitch_error:
                            st.session_state.audio_bytes = None
                            st.markdown(f'<div class="error-box">{stitch_error}</div>', unsafe_allow_html=True)
                        else:
                            st.session_state.audio_bytes = final_audio
                            st.success("✅ Podcast episode generated successfully!")
        else:
            # --- STANDARD SINGLE-VOICE MODE ---
            if not selected_voice_id:
                st.error("❌ Please select a voice from the sidebar.")
            else:
                st.session_state.podcast_script = None  # Clear any previous script
                with st.spinner("🎵 Synthesizing speech... This may take a moment."):
                    audio_bytes, error = generate_speech(
                        api_key=api_key,
                        voice_id=selected_voice_id,
                        text=input_text,
                        model_id=model_id,
                        stability=stability,
                        similarity_boost=similarity_boost
                    )
                
                if audio_bytes:
                    st.session_state.audio_bytes = audio_bytes
                    st.success("✅ Audio generated successfully!")
                else:
                    st.session_state.audio_bytes = None
                    st.markdown(f'<div class="error-box">{error}</div>', unsafe_allow_html=True)
    
    # --- Audio Playback & Download ---
    if st.session_state.audio_bytes:
        # Different header based on mode
        if st.session_state.podcast_script:
            st.markdown("### 🎧 Your Podcast Episode")
        else:
            st.markdown("### 🎧 Your Audio")
        
        # Audio player
        st.audio(st.session_state.audio_bytes, format='audio/mpeg')
        
        # Download button with appropriate filename
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            filename = "voiceforge_podcast.mp3" if st.session_state.podcast_script else "voiceforge_audio.mp3"
            st.download_button(
                label="⬇️ Download MP3",
                data=st.session_state.audio_bytes,
                file_name=filename,
                mime="audio/mpeg",
                use_container_width=True
            )
        
        # Show podcast script in expander (bonus feature)
        if st.session_state.podcast_script:
            with st.expander("📜 Read Along with the Script", expanded=False):
                for idx, line in enumerate(st.session_state.podcast_script):
                    speaker = line.get('speaker', 'Host')
                    text = line.get('text', '')
                    
                    # Style differently for each host
                    if speaker == "Host A":
                        st.markdown(f"**🅰️ {speaker}:** {text}")
                    else:
                        st.markdown(f"**🅱️ {speaker}:** {text}")
    
    # --- Footer ---
    st.markdown("---")
    st.markdown(
        """
        <div style="text-align: center; color: #666; font-size: 0.85rem;">
            <p>Built with ❤️ using Streamlit & ElevenLabs API</p>
            <p>💡 Tip: For best results, use clear punctuation and natural sentence structure.</p>
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
