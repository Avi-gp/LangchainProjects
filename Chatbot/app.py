import streamlit as st
import os
from dotenv import load_dotenv
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from langchain.schema import HumanMessage, SystemMessage

# Load environment variables
load_dotenv()

# Page configuration - Changed layout to wide for better container usage
st.set_page_config(
    page_title="AI Assistant",
    page_icon="🤖",
    layout="wide"  # Changed from "centered" to "wide"
)

# Custom CSS for enhanced UI with improved container sizing
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global font settings */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Main container width adjustments */
    .main .block-container {
        max-width: 1200px !important;  /* Increased from default 730px */
        padding-left: 2rem !important;
        padding-right: 2rem !important;
    }
    
    /* Chat container specific styling */
    .chat-container {
        max-width: 900px !important;  /* Wider chat area */
        margin: 0 auto !important;
        padding: 1rem !important;
    }
    
    .main-header {
        text-align: center;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 3rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
        letter-spacing: -0.02em;
    }
    .sub-header {
        text-align: center;
        color: #64748b;
        font-size: 1.2rem;
        font-weight: 400;
        margin-bottom: 2rem;
        letter-spacing: 0.01em;
    }
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 16px 20px;
        border-radius: 20px 20px 6px 20px;
        margin: 12px 0 12px auto;
        max-width: 70%;  /* Reduced from 75% for better balance */
        font-size: 16px;
        font-weight: 400;
        line-height: 1.5;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
        word-wrap: break-word;
        letter-spacing: 0.01em;
    }
    
    /* Enhanced bot message container with increased width */
    .stChatMessage {
        background: #ffffff;
        border-radius: 20px 20px 20px 6px;
        padding: 4px;
        margin: 12px auto 12px 0;
        max-width: 90% !important;  /* Increased from 85% to 90% */
        min-width: 300px !important;  /* Added minimum width */
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
        border: 1px solid #f1f5f9;
    }
    
    /* Bot message content styling with better spacing */
    .stChatMessage p {
        font-size: 16px !important;
        font-weight: 400 !important;
        line-height: 1.6 !important;
        color: #334155 !important;
        margin: 12px 16px !important;  /* Increased margins for better spacing */
        letter-spacing: 0.01em !important;
    }
    
    /* Code blocks in bot messages */
    .stChatMessage code {
        background-color: #1e293b !important;
        color: #e2e8f0 !important;
        padding: 4px 8px !important;  /* Increased padding */
        border-radius: 6px !important;
        font-family: 'JetBrains Mono', 'Fira Code', monospace !important;
        font-size: 14px !important;
        font-weight: 500 !important;
    }
    
    /* Pre blocks (code blocks) with better sizing */
    .stChatMessage pre {
        background-color: #1e293b !important;
        color: #e2e8f0 !important;
        padding: 20px !important;  /* Increased padding */
        border-radius: 12px !important;
        font-family: 'JetBrains Mono', 'Fira Code', monospace !important;
        font-size: 14px !important;
        line-height: 1.5 !important;
        overflow-x: auto !important;
        margin: 16px 0 !important;  /* Better margins */
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1) !important;
        width: calc(100% - 32px) !important;  /* Full width with padding consideration */
    }
    
    /* Headings in bot messages */
    .stChatMessage h1, .stChatMessage h2, .stChatMessage h3, 
    .stChatMessage h4, .stChatMessage h5, .stChatMessage h6 {
        color: #1e293b !important;
        font-weight: 600 !important;
        margin: 20px 16px 12px 16px !important;  /* Better spacing */
        letter-spacing: -0.01em !important;
    }
    
    /* Lists in bot messages with improved spacing */
    .stChatMessage ul, .stChatMessage ol {
        margin: 12px 16px !important;  /* Increased margins */
        padding-left: 24px !important;  /* Increased padding */
    }
    
    .stChatMessage li {
        margin: 6px 0 !important;  /* Increased margin */
        line-height: 1.6 !important;
        color: #334155 !important;
    }
    
    /* Input styling with wider container support */
    .input-container {
        max-width: 900px !important;
        margin: 0 auto !important;
        padding: 1rem !important;
    }
    
    .stTextInput > div > div > input {
        border-radius: 25px !important;
        border: 2px solid #e2e8f0 !important;
        padding: 14px 20px !important;
        font-size: 16px !important;
        font-weight: 400 !important;
        font-family: 'Inter', sans-serif !important;
        transition: all 0.3s ease !important;
        width: 100% !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #667eea !important;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1) !important;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 25px !important;
        padding: 14px 20px !important;
        font-weight: 600 !important;
        font-size: 16px !important;
        transition: all 0.3s ease !important;
        font-family: 'Inter', sans-serif !important;
        width: 100% !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4) !important;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background-color: #f8fafc;
    }
    
    /* Welcome message styling with better width */
    .welcome-container {
        text-align: center;
        padding: 3rem 2rem;
        color: #64748b;
        background: linear-gradient(135deg, #f8fafc 0%, #ffffff 100%);
        border-radius: 20px;
        margin: 2rem auto;  /* Centered */
        border: 1px solid #e2e8f0;
        max-width: 800px;  /* Controlled max width */
    }
    
    .welcome-container h3 {
        color: #334155;
        font-weight: 600;
        font-size: 1.5rem;
        margin-bottom: 1rem;
    }
    
    .welcome-container p {
        font-size: 1.1rem;
        line-height: 1.6;
        font-weight: 400;
    }
    
    /* Responsive adjustments */
    @media (max-width: 768px) {
        .main .block-container {
            max-width: 100% !important;
            padding-left: 1rem !important;
            padding-right: 1rem !important;
        }
        
        .chat-container, .input-container {
            max-width: 100% !important;
            padding: 0.5rem !important;
        }
        
        .user-message, .stChatMessage {
            max-width: 95% !important;
        }
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "model_ready" not in st.session_state:
    st.session_state.model_ready = False
if "input_key" not in st.session_state:
    st.session_state.input_key = 0

# Header
st.markdown('<h1 class="main-header">🤖 AI Assistant</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Powered by NVIDIA AI & LangChain</p>', unsafe_allow_html=True)

# Initialize model if not ready
if not st.session_state.model_ready:
    nvidia_api_key = os.getenv("NVIDIA_API_KEY")
    
    if not nvidia_api_key:
        st.error("❌ NVIDIA_API_KEY not found in .env file")
        st.info("💡 Create a .env file with: NVIDIA_API_KEY=your_api_key_here")
        st.stop()
    
    try:
        with st.spinner("🔄 Initializing AI model..."):
            st.session_state.llm = ChatNVIDIA(
                model="meta/llama3-8b-instruct",
                api_key=nvidia_api_key,
                temperature=0.7
            )
            st.session_state.model_ready = True
        st.success("✅ AI Assistant ready!")
        st.rerun()
    except Exception as e:
        st.error(f"❌ Error initializing model: {e}")
        st.stop()

# Chat display area with improved container
st.markdown("### 💬 Conversation")

# Create wider chat container
chat_container = st.container()

with chat_container:
    # Add a div with custom class for better width control
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    
    if not st.session_state.messages:
        st.markdown("""
        <div class="welcome-container">
            <h3>👋 Welcome!</h3>
            <p>Start a conversation by typing a message below. I'm here to help with questions, coding, explanations, and more!</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Display chat messages with proper formatting
        for message in st.session_state.messages:
            if message["role"] == "user":
                # User message - styled bubble
                st.markdown(f"""
                <div style="display: flex; justify-content: flex-end; margin: 10px 0;">
                    <div class="user-message">
                        {message["content"]}
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                # Bot message - use streamlit chat message for proper formatting
                with st.chat_message("assistant"):
                    st.markdown(message["content"])
    
    st.markdown('</div>', unsafe_allow_html=True)

# Input section with improved container
st.markdown("---")

# Create input container with better width
st.markdown('<div class="input-container">', unsafe_allow_html=True)

# Use form to handle both Enter key and Send button
with st.form(key=f"chat_form_{st.session_state.input_key}", clear_on_submit=True):
    col1, col2 = st.columns([5, 1])  # Changed ratio from [4,1] to [5,1] for wider input
    
    with col1:
        user_input = st.text_input(
            "Your message:",
            placeholder="Type your message here....",
            key=f"user_input_{st.session_state.input_key}",
            label_visibility="collapsed"
        )
    
    with col2:
        send_button = st.form_submit_button("Send 📤", use_container_width=True)

st.markdown('</div>', unsafe_allow_html=True)

# Handle message sending (both Enter key and Send button)
if send_button and user_input and user_input.strip():
    # Add user message to chat
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Generate AI response
    with st.spinner("🤔 AI is thinking..."):
        try:
            # Create messages for LangChain
            messages = [
                SystemMessage(content="You are a helpful and friendly AI assistant. Provide clear, concise, and helpful responses."),
                HumanMessage(content=user_input)
            ]
            
            # Get response from model
            response = st.session_state.llm.invoke(messages)
            bot_response = response.content
            
            # Add bot response to chat
            st.session_state.messages.append({"role": "assistant", "content": bot_response})
            
        except Exception as e:
            error_message = f"Sorry, I encountered an error: {str(e)}"
            st.session_state.messages.append({"role": "assistant", "content": error_message})
    
    # Clear input by incrementing key and refresh
    st.session_state.input_key += 1
    st.rerun()

elif send_button and not user_input.strip():
    st.warning("⚠️ Please enter a message before sending.")

# Sidebar with controls
with st.sidebar:
    st.markdown("### 🎛️ Controls")
    
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.input_key += 1  # Also clear any pending input
        st.rerun()
    
    st.markdown("---")
    st.markdown("### ℹ️ About")
    st.markdown("""
    This AI chatbot uses:
    - **LangChain** for AI integration
    - **NVIDIA AI** for language models  
    - **Streamlit** for the interface
    
    Simply type your message and press Send to chat!
    """)
    
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; padding: 10px; color: #64748b; font-size: 0.9rem;">
        <strong>Made by Suryansh Gupta</strong><br>
        © 2025 AI Assistant
    </div>
    """, unsafe_allow_html=True)

# Auto-scroll to bottom of chat
if st.session_state.messages:
    st.markdown("""
    <script>
    var element = document.querySelector('.main');
    element.scrollTop = element.scrollHeight;
    </script>
    """, unsafe_allow_html=True)