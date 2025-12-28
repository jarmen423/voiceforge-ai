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

Usage:
    Run the application with Streamlit:
        $ streamlit run app.py

Environment Variables:
    ELEVENLABS_API_KEY: Optional. Your ElevenLabs API key for authentication.

Example:
    $ export ELEVENLABS_API_KEY="your_api_key_here"
    $ streamlit run app.py
"""

import os
import io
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
        
        # --- Voice Selection ---
        st.markdown("### 🎤 Voice Selection")
        
        voices = []
        selected_voice_id = None
        
        if api_key:
            with st.spinner("Loading voices..."):
                voices = fetch_voices(api_key)
            
            if voices:
                # Create formatted options for dropdown
                voice_options = {
                    f"{v['name']} ({v['category'].title()})": v['voice_id'] 
                    for v in voices
                }
                
                selected_voice = st.selectbox(
                    "Choose a voice",
                    options=list(voice_options.keys()),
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
        generate_button = st.button(
            "🎙️ Generate Audio",
            disabled=not (api_key and selected_voice_id and input_text),
            use_container_width=True
        )
    
    # Initialize session state for audio
    if 'audio_bytes' not in st.session_state:
        st.session_state.audio_bytes = None
    
    # Handle generation
    if generate_button:
        if not api_key:
            st.error("❌ Please enter your ElevenLabs API key in the sidebar.")
        elif not selected_voice_id:
            st.error("❌ Please select a voice from the sidebar.")
        elif not input_text.strip():
            st.error("❌ Please enter some text or upload a document.")
        else:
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
        st.markdown("### 🎧 Your Audio")
        
        # Audio player
        st.audio(st.session_state.audio_bytes, format='audio/mpeg')
        
        # Download button
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            st.download_button(
                label="⬇️ Download MP3",
                data=st.session_state.audio_bytes,
                file_name="voiceforge_audio.mp3",
                mime="audio/mpeg",
                use_container_width=True
            )
    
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
