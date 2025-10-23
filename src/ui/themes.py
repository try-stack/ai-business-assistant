"""
Theme management and customization for the AI Customer Service Agent UI.
"""

import streamlit as st

def create_theme_selector():
    """Create a theme selector in the sidebar."""
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("**🎨 Theme Settings**")
    
    # Theme options
    themes = {
        "Default": {
            "primary": "#667eea",
            "secondary": "#764ba2", 
            "background": "#ffffff",
            "text": "#333333"
        },
        "Dark Mode": {
            "primary": "#4facfe",
            "secondary": "#00f2fe",
            "background": "#1e1e1e",
            "text": "#ffffff"
        },
        "Professional": {
            "primary": "#2c3e50",
            "secondary": "#3498db",
            "background": "#ffffff", 
            "text": "#2c3e50"
        },
        "Warm": {
            "primary": "#ff6b6b",
            "secondary": "#feca57",
            "background": "#ffffff",
            "text": "#333333"
        }
    }
    
    selected_theme = st.sidebar.selectbox("Select Theme:", list(themes.keys()))
    
    if "theme" not in st.session_state:
        st.session_state.theme = "Default"
    
    if selected_theme != st.session_state.theme:
        st.session_state.theme = selected_theme
        st.rerun()
    
    return themes[selected_theme]

def apply_theme_css(theme_colors):
    """Apply theme colors to the UI."""
    
    theme_css = f"""
    <style>
    /* Apply theme colors */
    :root {{
        --primary-color: {theme_colors["primary"]};
        --secondary-color: {theme_colors["secondary"]};
        --background-color: {theme_colors["background"]};
        --text-color: {theme_colors["text"]};
    }}
    
    /* Update existing styles with theme colors */
    .custom-header {{
        background: linear-gradient(90deg, var(--primary-color) 0%, var(--secondary-color) 100%);
    }}
    
    .metric-card {{
        background: var(--background-color);
        color: var(--text-color);
        border-left-color: var(--primary-color);
    }}
    
    .metric-card h3 {{
        color: var(--primary-color);
    }}
    
    .feature-card {{
        background: var(--background-color);
        color: var(--text-color);
    }}
    
    .feature-card h3 {{
        color: var(--primary-color);
    }}
    
    .stButton > button {{
        background: linear-gradient(90deg, var(--primary-color) 0%, var(--secondary-color) 100%);
    }}
    
    .user-message {{
        background: linear-gradient(135deg, var(--primary-color) 0%, var(--secondary-color) 100%);
    }}
    
    /* Dark mode specific adjustments */
    {f'''
    .main {{
        background-color: var(--background-color);
        color: var(--text-color);
    }}
    
    .chat-container {{
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.1);
    }}
    
    .bot-message {{
        background: rgba(255,255,255,0.1);
        color: var(--text-color);
        border: 1px solid rgba(255,255,255,0.1);
    }}
    ''' if theme_colors["background"] == "#1e1e1e" else ""}
    </style>
    """
    
    st.markdown(theme_css, unsafe_allow_html=True)

def create_accessibility_options():
    """Create accessibility options in the sidebar."""
    
    st.sidebar.markdown("**♿ Accessibility**")
    
    # Font size adjustment
    font_size = st.sidebar.slider("Font Size", 12, 20, 14)
    
    # High contrast mode
    high_contrast = st.sidebar.checkbox("High Contrast Mode")
    
    # Reduced motion
    reduced_motion = st.sidebar.checkbox("Reduce Animations")
    
    if high_contrast or font_size != 14 or reduced_motion:
        accessibility_css = f"""
        <style>
        {f"body {{ font-size: {font_size}px; }}" if font_size != 14 else ""}
        
        {'''
        .metric-card, .feature-card, .message-bubble {
            border: 2px solid !important;
        }
        .stButton > button {
            border: 2px solid white !important;
        }
        ''' if high_contrast else ""}
        
        {'''
        * {
            transition: none !important;
            animation: none !important;
        }
        .loading-spinner {
            animation: none !important;
        }
        ''' if reduced_motion else ""}
        </style>
        """
        
        st.markdown(accessibility_css, unsafe_allow_html=True)

def create_layout_options():
    """Create layout customization options."""
    
    st.sidebar.markdown("**📐 Layout Options**")
    
    # Sidebar width
    sidebar_width = st.sidebar.selectbox("Sidebar Width", ["Normal", "Wide", "Narrow"])
    
    # Chat bubble style
    bubble_style = st.sidebar.selectbox("Message Style", ["Rounded", "Square", "Minimal"])
    
    # Compact mode
    compact_mode = st.sidebar.checkbox("Compact Mode")
    
    layout_css = f"""
    <style>
    {'''
    .message-bubble {
        padding: 0.4rem 0.6rem;
        margin: 0.25rem 0;
        font-size: 0.9rem;
    }
    .metric-card {
        padding: 1rem;
    }
    ''' if compact_mode else ""}
    
    {f'''
    .message-bubble {{
        border-radius: {"5px" if bubble_style == "Square" else "18px" if bubble_style == "Rounded" else "0px"};
    }}
    ''' if bubble_style != "Rounded" else ""}
    </style>
    """
    
    st.markdown(layout_css, unsafe_allow_html=True)

def save_user_preferences():
    """Save user theme and accessibility preferences."""
    
    if st.sidebar.button("💾 Save Preferences"):
        preferences = {
            "theme": st.session_state.get("theme", "Default"),
            "font_size": st.session_state.get("font_size", 14),
            "high_contrast": st.session_state.get("high_contrast", False),
            "reduced_motion": st.session_state.get("reduced_motion", False),
            "compact_mode": st.session_state.get("compact_mode", False)
        }
        
        # In a real app, you'd save this to a database or local storage
        st.sidebar.success("✅ Preferences saved!")
        
    if st.sidebar.button("🔄 Reset to Default"):
        # Reset all theme preferences
        for key in ["theme", "font_size", "high_contrast", "reduced_motion", "compact_mode"]:
            if key in st.session_state:
                del st.session_state[key]
        st.sidebar.success("✅ Reset to defaults!")
        st.rerun()

def apply_custom_theming():
    """Apply complete custom theming system."""
    
    # Get theme colors
    theme_colors = create_theme_selector()
    
    # Apply theme CSS
    apply_theme_css(theme_colors)
    
    # Add accessibility options
    create_accessibility_options()
    
    # Add layout options  
    create_layout_options()
    
    # Add save preferences
    save_user_preferences()
    
    return theme_colors