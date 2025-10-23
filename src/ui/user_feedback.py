"""
User-friendly error handling and feedback utilities for the AI Business Assistant.
Provides consistent error messages, loading states, and user guidance.
"""

import streamlit as st
import functools
import traceback
from typing import Callable, Any, Optional
import time

def safe_execute(func: Callable, error_message: str = "An error occurred", show_details: bool = False):
    """
    Safely execute a function with user-friendly error handling.
    
    Args:
        func: Function to execute
        error_message: Custom error message to show users
        show_details: Whether to show technical error details
    """
    try:
        return func()
    except ImportError as e:
        st.error(f"""
        **📦 Missing Dependency**
        
        {error_message}
        
        **What happened:** A required package is not installed.
        
        **How to fix:** Install the missing package using:
        ```bash
        pip install {str(e).split("'")[1] if "'" in str(e) else "required-package"}
        ```
        """)
        if show_details:
            st.code(f"Technical details: {str(e)}")
    except ConnectionError as e:
        st.error(f"""
        **🌐 Connection Issue**
        
        {error_message}
        
        **What happened:** Unable to connect to required services.
        
        **How to fix:**
        - Check your internet connection
        - Verify API services are running
        - Try refreshing the page
        """)
        if show_details:
            st.code(f"Technical details: {str(e)}")
    except Exception as e:
        st.error(f"""
        **⚠️ Unexpected Error**
        
        {error_message}
        
        **What happened:** An unexpected error occurred.
        
        **How to fix:**
        - Try refreshing the page
        - Select a different tool from the sidebar
        - Contact support if the issue persists
        """)
        if show_details:
            with st.expander("🔍 Technical Details"):
                st.code(traceback.format_exc())

def with_loading(message: str = "Loading...", delay: float = 0.1):
    """
    Decorator to show loading spinner for functions.
    
    Args:
        message: Loading message to display
        delay: Minimum delay to show spinner
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            with st.spinner(message):
                time.sleep(delay)
                return func(*args, **kwargs)
        return wrapper
    return decorator

def show_success_message(title: str, message: str, duration: int = 3):
    """
    Show a success message with automatic dismissal.
    
    Args:
        title: Success title
        message: Success message
        duration: Duration to show message (seconds)
    """
    success_container = st.empty()
    success_container.success(f"**✅ {title}**\n\n{message}")
    
    # Auto-dismiss after duration
    time.sleep(duration)
    success_container.empty()

def show_warning_message(title: str, message: str, action_text: str = None, action_key: str = None):
    """
    Show a warning message with optional action button.
    
    Args:
        title: Warning title
        message: Warning message
        action_text: Text for action button
        action_key: Unique key for action button
    """
    warning_container = st.container()
    
    with warning_container:
        st.warning(f"**⚠️ {title}**\n\n{message}")
        
        if action_text and action_key:
            if st.button(action_text, key=action_key):
                return True
    
    return False

def create_feature_card(title: str, description: str, icon: str, status: str = "available", key: str = None):
    """
    Create a feature card with status indicator.
    
    Args:
        title: Feature title
        description: Feature description
        icon: Feature icon
        status: Feature status (available, limited, unavailable)
        key: Unique key for interactive elements
    """
    # Status colors
    status_colors = {
        "available": "#10b981",
        "limited": "#f59e0b", 
        "unavailable": "#ef4444"
    }
    
    status_text = {
        "available": "✅ Available",
        "limited": "⚠️ Limited",
        "unavailable": "❌ Unavailable"
    }
    
    color = status_colors.get(status, "#6b7280")
    status_display = status_text.get(status, "Unknown")
    
    st.markdown(f"""
    <div style="border: 2px solid {color}; border-radius: 15px; padding: 1.5rem; 
                background: linear-gradient(135deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0.05) 100%);
                margin: 1rem 0;">
        <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
            <span style="font-size: 2rem; margin-right: 0.5rem;">{icon}</span>
            <h3 style="margin: 0; color: {color};">{title}</h3>
        </div>
        <p style="margin: 0.5rem 0; color: #666;">{description}</p>
        <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 1rem;">
            <span style="color: {color}; font-weight: bold; font-size: 0.9rem;">{status_display}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    return status == "available"

def create_progress_indicator(current: int, total: int, label: str = "Progress"):
    """
    Create a visual progress indicator.
    
    Args:
        current: Current progress
        total: Total steps
        label: Progress label
    """
    percentage = (current / total) * 100 if total > 0 else 0
    
    st.markdown(f"""
    <div style="margin: 1rem 0;">
        <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
            <span style="font-weight: bold;">{label}</span>
            <span>{current}/{total} ({percentage:.0f}%)</span>
        </div>
        <div style="background: #e5e7eb; border-radius: 10px; height: 10px; overflow: hidden;">
            <div style="background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                        width: {percentage}%; height: 100%; transition: width 0.3s ease;"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

def create_info_panel(title: str, content: str, type: str = "info"):
    """
    Create an informational panel with different types.
    
    Args:
        title: Panel title
        content: Panel content
        type: Panel type (info, tip, warning, error)
    """
    colors = {
        "info": "#3b82f6",
        "tip": "#10b981",
        "warning": "#f59e0b",
        "error": "#ef4444"
    }
    
    icons = {
        "info": "ℹ️",
        "tip": "💡",
        "warning": "⚠️",
        "error": "❌"
    }
    
    color = colors.get(type, "#3b82f6")
    icon = icons.get(type, "ℹ️")
    
    st.markdown(f"""
    <div style="border-left: 4px solid {color}; background: rgba({color[1:3]}, {color[3:5]}, {color[5:7]}, 0.1); 
                padding: 1rem; border-radius: 0 8px 8px 0; margin: 1rem 0;">
        <h4 style="margin: 0 0 0.5rem 0; color: {color};">{icon} {title}</h4>
        <p style="margin: 0; color: #374151;">{content}</p>
    </div>
    """, unsafe_allow_html=True)

def create_quick_actions_panel(actions: list, title: str = "Quick Actions"):
    """
    Create a panel with quick action buttons.
    
    Args:
        actions: List of action dictionaries with 'label', 'help', and 'key'
        title: Panel title
    """
    st.markdown(f"### {title}")
    
    cols = st.columns(len(actions))
    
    results = {}
    for i, action in enumerate(actions):
        with cols[i]:
            results[action['key']] = st.button(
                action['label'],
                help=action.get('help', ''),
                key=action['key'],
                use_container_width=True
            )
    
    return results

def create_stats_dashboard(stats: dict, title: str = "Statistics"):
    """
    Create a statistics dashboard with metrics.
    
    Args:
        stats: Dictionary of stat_name: value pairs
        title: Dashboard title
    """
    st.markdown(f"### {title}")
    
    cols = st.columns(len(stats))
    
    for i, (stat_name, value) in enumerate(stats.items()):
        with cols[i]:
            # Determine if value is good/bad based on common patterns
            if isinstance(value, (int, float)):
                if "error" in stat_name.lower() or "failed" in stat_name.lower():
                    delta_color = "inverse" if value > 0 else "normal"
                else:
                    delta_color = "normal"
            else:
                delta_color = "off"
            
            st.metric(
                label=stat_name.replace('_', ' ').title(),
                value=value,
                delta_color=delta_color
            )

def create_notification_system():
    """
    Create a notification system for displaying alerts.
    """
    if "notifications" not in st.session_state:
        st.session_state.notifications = []
    
    # Display notifications
    for i, notification in enumerate(st.session_state.notifications):
        if notification['type'] == 'success':
            st.success(f"✅ {notification['message']}")
        elif notification['type'] == 'error':
            st.error(f"❌ {notification['message']}")
        elif notification['type'] == 'warning':
            st.warning(f"⚠️ {notification['message']}")
        else:
            st.info(f"ℹ️ {notification['message']}")
    
    # Clear notifications after displaying
    if st.session_state.notifications:
        time.sleep(0.1)  # Brief pause to let user see
        st.session_state.notifications = []

def add_notification(message: str, type: str = "info"):
    """
    Add a notification to be displayed.
    
    Args:
        message: Notification message
        type: Notification type (success, error, warning, info)
    """
    if "notifications" not in st.session_state:
        st.session_state.notifications = []
    
    st.session_state.notifications.append({
        'message': message,
        'type': type
    })

def create_help_tooltip(text: str, help_text: str):
    """
    Create text with a help tooltip.
    
    Args:
        text: Main text to display
        help_text: Tooltip help text
    """
    st.markdown(f"""
    <div style="display: inline-block; position: relative;">
        <span>{text}</span>
        <span style="margin-left: 0.5rem; color: #6b7280; cursor: help;" title="{help_text}">❓</span>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    # Demo of user-friendly components
    st.title("🚀 User-Friendly Components Demo")
    
    # Feature cards
    create_feature_card("AI Chat", "Intelligent conversations with customers", "🤖", "available")
    create_feature_card("Analytics", "Advanced business insights", "📊", "limited")
    create_feature_card("API Integration", "Connect external services", "🔌", "unavailable")
    
    # Progress indicator
    create_progress_indicator(3, 5, "Setup Progress")
    
    # Info panels
    create_info_panel("Getting Started", "Welcome to the AI Business Assistant! Start by selecting your mode.", "tip")
    create_info_panel("Important Notice", "Some features require additional configuration.", "warning")
    
    # Quick actions
    actions = [
        {"label": "📊 View Dashboard", "help": "Go to main dashboard", "key": "dashboard"},
        {"label": "💬 Start Chat", "help": "Begin AI conversation", "key": "chat"},
        {"label": "⚙️ Settings", "help": "Configure application", "key": "settings"}
    ]
    results = create_quick_actions_panel(actions)
    
    # Stats dashboard
    stats = {
        "Active Users": 245,
        "Success Rate": "94.2%", 
        "Response Time": "1.2s",
        "Satisfaction": "4.8/5"
    }
    create_stats_dashboard(stats)