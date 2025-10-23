"""
Enhanced UI styles and components for the AI Customer Service Agent.
"""

import streamlit as st

def load_custom_css():
    """Load custom CSS for enhanced UI styling."""
    
    css = """
    <style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global Styles */
    .main {
        font-family: 'Inter', sans-serif;
    }
    
    /* Custom header */
    .custom-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        margin-bottom: 1rem;
        text-align: center;
    }
    
    .custom-header h1 {
        margin: 0;
        font-weight: 600;
        font-size: 2rem;
    }
    
    .custom-header p {
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
    }
    
    /* Chat container */
    .chat-container {
        background: #f8f9fa;
        border-radius: 15px;
        padding: 1rem;
        min-height: 400px;
        max-height: 600px;
        overflow-y: auto;
        border: 1px solid #e9ecef;
    }
    
    /* Message bubbles */
    .message-bubble {
        padding: 0.8rem 1rem;
        border-radius: 18px;
        margin: 0.5rem 0;
        max-width: 80%;
        word-wrap: break-word;
    }
    
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        margin-left: auto;
        text-align: right;
    }
    
    .bot-message {
        background: #ffffff;
        color: #333;
        border: 1px solid #e9ecef;
        margin-right: auto;
    }
    
    /* Metrics cards */
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 15px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        border-left: 4px solid #667eea;
        margin: 0.5rem 0;
    }
    
    .metric-card h3 {
        margin: 0 0 0.5rem 0;
        color: #667eea;
        font-size: 1.1rem;
        font-weight: 600;
    }
    
    .metric-card .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #333;
        margin: 0;
    }
    
    /* Status indicators */
    .status-online {
        color: #28a745;
        font-weight: 600;
    }
    
    .status-offline {
        color: #dc3545;
        font-weight: 600;
    }
    
    .status-warning {
        color: #ffc107;
        font-weight: 600;
    }
    
    /* Feature cards */
    .feature-card {
        background: white;
        padding: 1.5rem;
        border-radius: 15px;
        box-shadow: 0 2px 15px rgba(0,0,0,0.08);
        border: 1px solid #f0f0f0;
        margin: 1rem 0;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .feature-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
    }
    
    /* Sidebar styling */
    .sidebar .sidebar-content {
        background: #f8f9fa;
    }
    
    /* Button styles */
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 25px;
        border: none;
        padding: 0.5rem 1.5rem;
        font-weight: 500;
        transition: transform 0.2s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }
    
    /* Success/Error alerts */
    .alert-success {
        background: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 0.75rem 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    
    .alert-error {
        background: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
        padding: 0.75rem 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    
    .alert-info {
        background: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460;
        padding: 0.75rem 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    
    /* Loading animation */
    .loading-spinner {
        display: inline-block;
        width: 20px;
        height: 20px;
        border: 3px solid #f3f3f3;
        border-top: 3px solid #667eea;
        border-radius: 50%;
        animation: spin 1s linear infinite;
        margin-right: 0.5rem;
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    /* Navigation pills */
    .nav-pill {
        background: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 20px;
        padding: 0.4rem 1rem;
        margin: 0.2rem;
        cursor: pointer;
        transition: all 0.3s ease;
    }
    
    .nav-pill.active {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-color: #667eea;
    }
    
    /* Code blocks */
    .stCode {
        border-radius: 10px;
        border: 1px solid #e9ecef;
    }
    
    /* Tables */
    .stDataFrame {
        border-radius: 10px;
        border: 1px solid #e9ecef;
        overflow: hidden;
    }
    
    /* Hide streamlit menu and footer */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #667eea;
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #764ba2;
    }
    </style>
    """
    
    st.markdown(css, unsafe_allow_html=True)

def create_custom_header(title: str, description: str = "", icon: str = "🤖"):
    """Create a custom styled header."""
    
    header_html = f"""
    <div class="custom-header">
        <h1>{icon} {title}</h1>
        {f"<p>{description}</p>" if description else ""}
    </div>
    """
    
    st.markdown(header_html, unsafe_allow_html=True)

def create_metric_card(title: str, value: str, icon: str = "", delta: str = None):
    """Create a custom metric card."""
    
    delta_html = ""
    if delta:
        delta_color = "green" if not delta.startswith("-") else "red"
        delta_html = f'<p style="color: {delta_color}; margin: 0; font-size: 0.9rem;">{delta}</p>'
    
    card_html = f"""
    <div class="metric-card">
        <h3>{icon} {title}</h3>
        <p class="metric-value">{value}</p>
        {delta_html}
    </div>
    """
    
    st.markdown(card_html, unsafe_allow_html=True)

def create_feature_card(title: str, description: str, icon: str, button_text: str = None, button_key: str = None):
    """Create a feature card with optional button."""
    
    button_html = ""
    if button_text and button_key:
        button_html = f"""
        <button onclick="window.parent.document.querySelector('[data-testid=\'{button_key}\'] button').click()" 
                style="background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                       color: white; border: none; padding: 0.5rem 1rem; 
                       border-radius: 20px; cursor: pointer; margin-top: 1rem;">
            {button_text}
        </button>
        """
    
    card_html = f"""
    <div class="feature-card">
        <h3 style="color: #667eea; margin: 0 0 0.5rem 0; font-size: 1.2rem;">
            {icon} {title}
        </h3>
        <p style="color: #666; margin: 0; line-height: 1.5;">
            {description}
        </p>
        {button_html}
    </div>
    """
    
    st.markdown(card_html, unsafe_allow_html=True)

def create_status_indicator(status: str, text: str):
    """Create a status indicator."""
    
    status_class = f"status-{status.lower()}"
    
    status_html = f"""
    <p class="{status_class}">
        {"🟢" if status.lower() == "online" else "🔴" if status.lower() == "offline" else "🟡"} {text}
    </p>
    """
    
    st.markdown(status_html, unsafe_allow_html=True)

def create_alert(message: str, alert_type: str = "info"):
    """Create a custom alert box."""
    
    icons = {
        "success": "✅",
        "error": "❌", 
        "warning": "⚠️",
        "info": "ℹ️"
    }
    
    alert_html = f"""
    <div class="alert-{alert_type}">
        {icons.get(alert_type, "ℹ️")} {message}
    </div>
    """
    
    st.markdown(alert_html, unsafe_allow_html=True)

def create_chat_bubble(message: str, role: str, timestamp: str = None):
    """Create a styled chat message bubble."""
    
    bubble_class = "user-message" if role == "user" else "bot-message"
    icon = "👤" if role == "user" else "🤖"
    
    timestamp_html = ""
    if timestamp:
        timestamp_html = f'<small style="opacity: 0.7; font-size: 0.8rem;">{timestamp}</small>'
    
    bubble_html = f"""
    <div class="message-bubble {bubble_class}">
        <div style="display: flex; align-items: center; margin-bottom: 0.3rem;">
            <span style="margin-right: 0.5rem;">{icon}</span>
            <strong>{role.title()}</strong>
            <div style="margin-left: auto;">{timestamp_html}</div>
        </div>
        <div>{message}</div>
    </div>
    """
    
    st.markdown(bubble_html, unsafe_allow_html=True)

def create_loading_indicator(text: str = "Processing..."):
    """Create a loading indicator."""
    
    loading_html = f"""
    <div style="display: flex; align-items: center; padding: 1rem;">
        <div class="loading-spinner"></div>
        <span>{text}</span>
    </div>
    """
    
    st.markdown(loading_html, unsafe_allow_html=True)

def create_progress_bar(progress: float, text: str = ""):
    """Create a custom progress bar."""
    
    progress_html = f"""
    <div style="background: #f0f0f0; border-radius: 10px; overflow: hidden; margin: 1rem 0;">
        <div style="background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                    height: 20px; width: {progress}%; 
                    transition: width 0.3s ease;"></div>
    </div>
    {f'<p style="text-align: center; margin: 0.5rem 0; color: #666;">{text}</p>' if text else ""}
    """
    
    st.markdown(progress_html, unsafe_allow_html=True)