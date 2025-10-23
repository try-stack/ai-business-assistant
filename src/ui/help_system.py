"""
Help and tutorial system for the AI Customer Service Agent UI.
"""

import streamlit as st

def create_help_system():
    """Create an interactive help system."""
    
    st.sidebar.markdown("---")
    
    # Help toggle
    if st.sidebar.button("❓ Show Help"):
        st.session_state.show_help = not st.session_state.get("show_help", False)
    
    if st.session_state.get("show_help", False):
        show_contextual_help()

def show_contextual_help():
    """Show contextual help based on current page."""
    
    help_content = {
        "chat": {
            "title": "💬 Chat Interface Help",
            "tips": [
                "Type your message in the input box and press Enter or click Send",
                "View message analytics by expanding the 'Message Analytics' section",
                "Start a new conversation anytime using the 'New Conversation' button",
                "Export your chat history using the 'Export Chat' button"
            ]
        },
        "dashboard": {
            "title": "📊 Dashboard Help", 
            "tips": [
                "Monitor real-time metrics and KPIs in the top row",
                "View conversation trends in the line chart",
                "Check intent distribution to understand common queries", 
                "Monitor system health in the status panel"
            ]
        },
        "llm": {
            "title": "🧠 LLM Features Help",
            "tips": [
                "Extract key information from customer messages",
                "Generate follow-up questions to better understand needs",
                "Summarize long conversations for quick review",
                "Assess response quality to improve AI performance"
            ]
        },
        "packages": {
            "title": "🐍 Package Manager Help",
            "tips": [
                "View all installed Python packages in the first tab",
                "Search and install new packages from PyPI",
                "Upgrade outdated packages to latest versions",
                "Manage requirements.txt for project dependencies"
            ]
        }
    }
    
    # Determine current page context
    current_page = "chat"  # Default
    # This could be enhanced to detect the actual current page
    
    help_info = help_content.get(current_page, help_content["chat"])
    
    st.sidebar.markdown(f"### {help_info['title']}")
    
    for tip in help_info["tips"]:
        st.sidebar.markdown(f"💡 {tip}")
    
    # Quick start guide
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🚀 Quick Start")
    st.sidebar.markdown("""
    1. **Start Chatting**: Type a message to begin
    2. **Explore Features**: Try different tabs
    3. **Customize**: Use theme settings
    4. **Monitor**: Check the dashboard
    """)

def create_onboarding_tour():
    """Create an onboarding tour for new users."""
    
    if "completed_tour" not in st.session_state:
        st.session_state.completed_tour = False
    
    if not st.session_state.completed_tour:
        st.info("""
        👋 **Welcome to the AI Customer Service Agent!** 
        
        This is your intelligent customer service platform. Here's what you can do:
        
        - **💬 Chat**: Interact with our AI agent for customer support
        - **📊 Dashboard**: Monitor performance and analytics  
        - **🧠 LLM Features**: Access advanced AI capabilities
        - **🐍 Package Manager**: Manage Python dependencies
        - **🎨 Themes**: Customize the interface to your liking
        
        Click 'Get Started' to begin exploring!
        """)
        
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("🚀 Get Started", use_container_width=True):
                st.session_state.completed_tour = True
                st.rerun()
        
        with col2:
            if st.button("❓ Show Tutorial", use_container_width=True):
                st.session_state.show_tutorial = True
    
    if st.session_state.get("show_tutorial", False):
        show_tutorial_modal()

def show_tutorial_modal():
    """Show an interactive tutorial modal."""
    
    tutorial_steps = [
        {
            "title": "💬 Chat Interface",
            "content": "Start conversations with our AI agent. Type your message and get instant responses with sentiment analysis.",
            "image": "🤖"
        },
        {
            "title": "📊 Dashboard",
            "content": "Monitor real-time metrics, conversation trends, and system health all in one place.",
            "image": "📈"
        },
        {
            "title": "🧠 Advanced Features", 
            "content": "Access powerful LLM capabilities like information extraction and quality assessment.",
            "image": "🧠"
        },
        {
            "title": "🎨 Customization",
            "content": "Personalize your experience with themes, accessibility options, and layout preferences.",
            "image": "🎨"
        }
    ]
    
    if "tutorial_step" not in st.session_state:
        st.session_state.tutorial_step = 0
    
    current_step = st.session_state.tutorial_step
    step_info = tutorial_steps[current_step]
    
    # Create modal-like container
    st.markdown("""
    <div style="position: fixed; top: 20%; left: 25%; right: 25%; 
                background: white; padding: 2rem; border-radius: 15px; 
                box-shadow: 0 10px 30px rgba(0,0,0,0.3); z-index: 1000;
                border: 2px solid #667eea;">
    """, unsafe_allow_html=True)
    
    # Tutorial content
    st.markdown(f"""
    <div style="text-align: center;">
        <div style="font-size: 4rem; margin-bottom: 1rem;">{step_info['image']}</div>
        <h2 style="color: #667eea; margin-bottom: 1rem;">{step_info['title']}</h2>
        <p style="color: #666; font-size: 1.1rem; line-height: 1.6;">
            {step_info['content']}
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Navigation buttons
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        if current_step > 0:
            if st.button("⬅️ Previous"):
                st.session_state.tutorial_step -= 1
                st.rerun()
    
    with col2:
        st.markdown(f"<center>{current_step + 1} / {len(tutorial_steps)}</center>", unsafe_allow_html=True)
    
    with col3:
        if current_step < len(tutorial_steps) - 1:
            if st.button("Next ➡️"):
                st.session_state.tutorial_step += 1
                st.rerun()
        else:
            if st.button("🎉 Finish"):
                st.session_state.show_tutorial = False
                st.session_state.completed_tour = True
                del st.session_state.tutorial_step
                st.rerun()
    
    # Skip button
    if st.button("Skip Tutorial"):
        st.session_state.show_tutorial = False
        st.session_state.completed_tour = True
        st.rerun()
    
    st.markdown("</div>", unsafe_allow_html=True)

def create_keyboard_shortcuts_help():
    """Display keyboard shortcuts."""
    
    if st.sidebar.button("⌨️ Keyboard Shortcuts"):
        st.session_state.show_shortcuts = not st.session_state.get("show_shortcuts", False)
    
    if st.session_state.get("show_shortcuts", False):
        st.sidebar.markdown("""
        ### ⌨️ Keyboard Shortcuts
        
        **Chat Interface:**
        - `Enter` - Send message
        - `Ctrl + N` - New conversation
        - `Ctrl + E` - Export chat
        
        **Navigation:**
        - `Ctrl + 1` - Chat Interface
        - `Ctrl + 2` - Dashboard  
        - `Ctrl + 3` - LLM Features
        - `Ctrl + 4` - Package Manager
        
        **General:**
        - `Ctrl + H` - Toggle help
        - `Ctrl + T` - Toggle theme
        - `F11` - Fullscreen
        """)

def show_feature_announcements():
    """Show announcements for new features."""
    
    announcements = [
        {
            "title": "🎉 New Enhanced Dashboard",
            "content": "Check out our new real-time dashboard with advanced analytics!",
            "type": "feature",
            "show": True
        },
        {
            "title": "🎨 Theme Customization",
            "content": "Personalize your experience with new theme options and accessibility features.",
            "type": "update", 
            "show": True
        }
    ]
    
    if "dismissed_announcements" not in st.session_state:
        st.session_state.dismissed_announcements = []
    
    for i, announcement in enumerate(announcements):
        if announcement["show"] and i not in st.session_state.dismissed_announcements:
            
            alert_type = "info" if announcement["type"] == "feature" else "success"
            
            col1, col2 = st.columns([10, 1])
            
            with col1:
                st.info(f"""
                **{announcement['title']}**
                
                {announcement['content']}
                """)
            
            with col2:
                if st.button("✕", key=f"dismiss_{i}"):
                    st.session_state.dismissed_announcements.append(i)
                    st.rerun()

def apply_help_system():
    """Apply the complete help system."""
    
    # Show onboarding for new users
    create_onboarding_tour()
    
    # Add help in sidebar
    create_help_system()
    
    # Add keyboard shortcuts
    create_keyboard_shortcuts_help()
    
    # Show feature announcements
    show_feature_announcements()