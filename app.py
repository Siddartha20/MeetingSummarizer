import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv
import tempfile
import time
import base64
import mimetypes

# Load API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("⚠️ API key not found! Please check your .env file")
    st.stop()

# Configure Gemini
genai.configure(api_key=api_key)

# Initialize theme in session state
if 'theme' not in st.session_state:
    st.session_state.theme = 'light'

# Page configuration
st.set_page_config(
    page_title="Meeting Summarizer AI",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Function to toggle theme
def toggle_theme():
    if st.session_state.theme == 'light':
        st.session_state.theme = 'dark'
    else:
        st.session_state.theme = 'light'

# Theme-specific CSS
if st.session_state.theme == 'dark':
    theme_css = """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
        
        * {
            font-family: 'Inter', sans-serif;
        }
        
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        
        .main {
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        }
        
        .block-container {
            padding-top: 3rem;
            padding-bottom: 3rem;
            max-width: 1400px;
        }
        
        .custom-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 2.5rem;
            border-radius: 20px;
            text-align: center;
            margin-bottom: 1.5rem;
            box-shadow: 0 10px 40px rgba(102, 126, 234, 0.3);
        }
        
        .custom-header h1 {
            color: white;
            font-size: 3rem;
            font-weight: 700;
            margin: 0;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }
        
        .custom-subtitle {
            text-align: center;
            color: #e5e7eb;
            font-size: 1.2rem;
            margin-bottom: 2rem;
            font-weight: 400;
        }
        
        .stFileUploader {
            background: rgba(255, 255, 255, 0.05);
            border: 2px dashed #667eea;
            border-radius: 15px;
            padding: 2rem;
            transition: all 0.3s ease;
        }
        
        .stFileUploader:hover {
            border-color: #764ba2;
            background: rgba(102, 126, 234, 0.1);
            transform: translateY(-2px);
        }
        
        .metric-card {
            background: linear-gradient(135deg, rgba(102, 126, 234, 0.15) 0%, rgba(118, 75, 162, 0.15) 100%);
            padding: 1.5rem;
            border-radius: 15px;
            text-align: center;
            border: 1px solid rgba(102, 126, 234, 0.3);
            transition: all 0.3s ease;
        }
        
        .metric-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 10px 30px rgba(102, 126, 234, 0.2);
        }
        
        .stButton > button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 12px;
            padding: 1rem 2rem;
            font-size: 1.1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            width: 100%;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        }
        
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
        }
        
        .output-card {
            background: rgba(255, 255, 255, 0.05);
            border-left: 4px solid #667eea;
            padding: 1.5rem;
            border-radius: 12px;
            margin: 1rem 0;
            backdrop-filter: blur(10px);
        }
        
        .output-card h3 {
            color: #667eea;
            margin-top: 0;
            font-size: 1.4rem;
        }
        
        .feature-card {
            background: rgba(255, 255, 255, 0.05);
            padding: 1.5rem;
            border-radius: 12px;
            margin: 1rem 0;
        }
        
        .feature-title {
            font-size: 1.2rem;
            font-weight: 600;
            color: #667eea;
            margin-bottom: 1rem;
        }
        
        .feature-list {
            list-style: none;
            padding: 0;
            margin: 0;
        }
        
        .feature-list li {
            padding: 0.5rem 0;
            color: #e5e7eb;
            font-size: 0.95rem;
        }
    </style>
    """
else:
    theme_css = """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
        
        * {
            font-family: 'Inter', sans-serif;
        }
        
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        
        .main {
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        }
        
        .block-container {
            padding-top: 3rem;
            padding-bottom: 3rem;
            max-width: 1400px;
        }
        
        .custom-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 2.5rem;
            border-radius: 20px;
            text-align: center;
            margin-bottom: 1.5rem;
            box-shadow: 0 10px 40px rgba(102, 126, 234, 0.3);
        }
        
        .custom-header h1 {
            color: white;
            font-size: 3rem;
            font-weight: 700;
            margin: 0;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }
        
        .custom-subtitle {
            text-align: center;
            color: #374151;
            font-size: 1.2rem;
            margin-bottom: 2rem;
            font-weight: 400;
        }
        
        .stFileUploader {
            background: white;
            border: 2px dashed #667eea;
            border-radius: 15px;
            padding: 2rem;
            transition: all 0.3s ease;
        }
        
        .stFileUploader:hover {
            border-color: #764ba2;
            background: #f9fafb;
            transform: translateY(-2px);
        }
        
        .metric-card {
            background: white;
            padding: 1.5rem;
            border-radius: 15px;
            text-align: center;
            border: 1px solid #e5e7eb;
            transition: all 0.3s ease;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        }
        
        .metric-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 10px 30px rgba(102, 126, 234, 0.15);
        }
        
        .stButton > button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 12px;
            padding: 1rem 2rem;
            font-size: 1.1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            width: 100%;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        }
        
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
        }
        
        .output-card {
            background: white;
            border-left: 4px solid #667eea;
            padding: 1.5rem;
            border-radius: 12px;
            margin: 1rem 0;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        }
        
        .output-card h3 {
            color: #667eea;
            margin-top: 0;
            font-size: 1.4rem;
        }
        
        .feature-card {
            background: white;
            padding: 1.5rem;
            border-radius: 12px;
            margin: 1rem 0;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        }
        
        .feature-title {
            font-size: 1.2rem;
            font-weight: 600;
            color: #667eea;
            margin-bottom: 1rem;
        }
        
        .feature-list {
            list-style: none;
            padding: 0;
            margin: 0;
        }
        
        .feature-list li {
            padding: 0.5rem 0;
            color: #374151;
            font-size: 0.95rem;
        }
    </style>
    """

# Common CSS for both themes
common_css = """
<style>
    div[data-testid="stFileUploader"] > label {
        font-size: 1.1rem !important;
        font-weight: 600 !important;
        color: #667eea !important;
    }
</style>
"""

st.markdown(theme_css, unsafe_allow_html=True)
st.markdown(common_css, unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    # THEME TOGGLE BUTTON
    button_text = "🌙 Switch to Dark Mode" if st.session_state.theme == 'light' else "☀️ Switch to Light Mode"
    
    if st.button(button_text, key="theme_toggle", use_container_width=True):
        toggle_theme()
        st.rerun()
    
    st.markdown("---")
    
    st.markdown("""
    <div class="feature-card">
        <div class="feature-title">✨ Premium Features</div>
        <ul class="feature-list">
            <li>🆓 Completely Free Forever</li>
            <li>🎯 1,500 Requests Daily</li>
            <li>🎙️ Audio & Video Support</li>
            <li>👥 Speaker Identification</li>
            <li>✅ Auto Action Items</li>
            <li>🌍 Multi-language Support</li>
            <li>⚡ Lightning Fast AI</li>
            <li>🔒 Secure & Private</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    st.markdown("""
    <div style='background: rgba(255,255,255,0.1); padding: 1.5rem; border-radius: 12px;'>
        <h3 style='margin-top: 0; font-size: 1.2rem;'>📁 Supported Formats</h3>
        <p style='margin: 0.8rem 0;'><strong>Audio:</strong> MP3, WAV, M4A, FLAC</p>
        <p style='margin: 0.8rem 0;'><strong>Video:</strong> MP4, MOV, AVI</p>
        <p style='margin: 0.8rem 0;'><strong>Max Size:</strong> 2 GB</p>
        <p style='margin: 0.8rem 0;'><strong>Max Duration:</strong> 9.5 hours</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    st.markdown("""
    <div style='background: rgba(255,255,255,0.1); padding: 1.5rem; border-radius: 12px;'>
        <h3 style='margin-top: 0; font-size: 1.2rem;'>💡 Pro Tips</h3>
        <ul style='font-size: 0.9rem; padding-left: 1.2rem; margin: 0.5rem 0;'>
            <li>Use high-quality audio</li>
            <li>Minimize background noise</li>
            <li>Clear speech works best</li>
            <li>Stable internet connection</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

# Header
st.markdown("""
<div class="custom-header">
    <h1>🎯 Meeting Summarizer AI</h1>
</div>
<p class="custom-subtitle">
    Transform your meetings into actionable insights with cutting-edge AI technology
</p>
""", unsafe_allow_html=True)

st.markdown("---")

# Upload section
st.markdown("<br>", unsafe_allow_html=True)
uploaded_file = st.file_uploader(
    "📤 Drop your meeting file here or click to browse",
    type=['mp3', 'wav', 'm4a', 'flac', 'mp4', 'mov', 'avi'],
    help="Upload audio or video files • Max: 2GB • Duration: Up to 9.5 hours",
    label_visibility="collapsed"
)

if uploaded_file:
    st.markdown("<br>", unsafe_allow_html=True)
    
    # File info metrics
    col1, col2, col3, col4 = st.columns(4)
    
    file_size_mb = uploaded_file.size / (1024 * 1024)
    file_ext = uploaded_file.name.split('.')[-1].upper()
    est_time = int(file_size_mb / 2) + 30
    
    text_color = "#374151" if st.session_state.theme == 'light' else "#e5e7eb"
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size: 2.5rem;">📄</div>
            <div style="font-size: 1.3rem; font-weight: 700; color: #667eea; margin: 0.5rem 0;">{file_ext}</div>
            <div style="font-size: 0.85rem; color: {text_color}; text-transform: uppercase; letter-spacing: 1px;">File Type</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size: 2.5rem;">💾</div>
            <div style="font-size: 1.3rem; font-weight: 700; color: #667eea; margin: 0.5rem 0;">{file_size_mb:.1f} MB</div>
            <div style="font-size: 0.85rem; color: {text_color}; text-transform: uppercase; letter-spacing: 1px;">File Size</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size: 2.5rem;">✅</div>
            <div style="font-size: 1.3rem; font-weight: 700; color: #10b981; margin: 0.5rem 0;">Ready</div>
            <div style="font-size: 0.85rem; color: {text_color}; text-transform: uppercase; letter-spacing: 1px;">Status</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size: 2.5rem;">⏱️</div>
            <div style="font-size: 1.3rem; font-weight: 700; color: #667eea; margin: 0.5rem 0;">~{est_time}s</div>
            <div style="font-size: 0.85rem; color: {text_color}; text-transform: uppercase; letter-spacing: 1px;">Est. Time</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # Media player
    col1, col2, col3 = st.columns([1, 3, 1])
    with col2:
        if uploaded_file.type.startswith('audio'):
            st.audio(uploaded_file)
        elif uploaded_file.type.startswith('video'):
            st.video(uploaded_file)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Process button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 Start AI Processing", use_container_width=True):
            try:
                # Progress tracking
                progress = st.progress(0)
                status = st.empty()
                
                # Save file temporarily
                status.info("💾 Saving file...")
                progress.progress(20)
                
                with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{uploaded_file.name}") as tmp:
                    tmp.write(uploaded_file.read())
                    tmp_path = tmp.name
                
                # FIXED: Use inline data instead of upload_file to avoid ragStoreName bug
                status.info("📤 Preparing file for processing...")
                progress.progress(30)
                
                # Read file and encode as base64
                with open(tmp_path, 'rb') as f:
                    file_bytes = base64.standard_b64encode(f.read()).decode('utf-8')
                
                # Get MIME type
                mime_type = mimetypes.guess_type(tmp_path)[0]
                if not mime_type:
                    if uploaded_file.type:
                        mime_type = uploaded_file.type
                    else:
                        # Default based on extension
                        ext = uploaded_file.name.split('.')[-1].lower()
                        mime_map = {
                            'mp3': 'audio/mp3',
                            'wav': 'audio/wav',
                            'm4a': 'audio/mp4',
                            'flac': 'audio/flac',
                            'mp4': 'video/mp4',
                            'mov': 'video/quicktime',
                            'avi': 'video/x-msvideo'
                        }
                        mime_type = mime_map.get(ext, 'audio/mp3')
                
                progress.progress(40)
                status.success("✅ File prepared successfully!")
                
                # Create model
                model = genai.GenerativeModel('gemini-2.0-flash-exp')
                
                # Generate transcript
                status.info("🎙️ Generating transcript...")
                progress.progress(50)
                
                transcript_prompt = """Provide a detailed, accurate transcript of this audio/video with:
- All spoken words transcribed verbatim
- Speaker labels (Speaker 1, Speaker 2, etc.) if multiple speakers
- Proper punctuation and formatting
- Clear paragraph breaks for readability
- Timestamps if possible

Format the output clearly and professionally."""
                
                # Use inline_data to avoid the ragStoreName bug
                transcript_response = model.generate_content([
                    transcript_prompt,
                    {
                        'inline_data': {
                            'mime_type': mime_type,
                            'data': file_bytes
                        }
                    }
                ])
                
                transcript = transcript_response.text
                progress.progress(70)
                status.success("✅ Transcript generated!")
                
                # Generate summary
                status.info("📝 Creating summary...")
                progress.progress(80)
                
                summary_prompt = f"""Based on this meeting transcript, provide:

1. **Executive Summary**: A concise 2-3 sentence overview
2. **Key Discussion Points**: Main topics discussed (bullet points)
3. **Decisions Made**: Any conclusions or agreements reached
4. **Action Items**: Specific tasks with responsible parties if mentioned

Transcript:
{transcript}

Format the response professionally with clear sections."""
                
                summary_response = model.generate_content(summary_prompt)
                summary = summary_response.text
                
                progress.progress(100)
                status.success("✅ All processing complete!")
                time.sleep(1)
                status.empty()
                progress.empty()
                
                # Display results
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("## 📊 Results")
                
                # Transcript section
                st.markdown("""
                <div class="output-card">
                    <h3>📄 Full Transcript</h3>
                </div>
                """, unsafe_allow_html=True)
                st.text_area("", transcript, height=300, label_visibility="collapsed")
                
                # Summary section
                st.markdown("""
                <div class="output-card">
                    <h3>📝 Meeting Summary & Action Items</h3>
                </div>
                """, unsafe_allow_html=True)
                st.markdown(summary)
                
                # Download buttons
                st.markdown("<br>", unsafe_allow_html=True)
                col1, col2 = st.columns(2)
                
                with col1:
                    st.download_button(
                        "⬇️ Download Transcript",
                        transcript,
                        file_name=f"transcript_{uploaded_file.name}.txt",
                        mime="text/plain",
                        use_container_width=True
                    )
                
                with col2:
                    st.download_button(
                        "⬇️ Download Summary",
                        summary,
                        file_name=f"summary_{uploaded_file.name}.txt",
                        mime="text/plain",
                        use_container_width=True
                    )
                
                # Clean up
                os.unlink(tmp_path)
                
            except Exception as e:
                st.error(f"❌ Error processing file: {str(e)}")
                st.error("Please try again with a different file or check your API key.")
else:
    # Empty state
    st.markdown("<br><br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
        <div style='text-align: center; padding: 3rem;'>
            <div style='font-size: 4rem; margin-bottom: 1rem;'>🎯</div>
            <h3 style='color: #667eea; margin-bottom: 1rem;'>Ready to Transform Your Meetings?</h3>
            <p style='font-size: 1.1rem; opacity: 0.8;'>Upload an audio or video file to get started</p>
        </div>
        """, unsafe_allow_html=True)
