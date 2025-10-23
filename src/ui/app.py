"""
AI Business Assistant - Intelligent Customer Service & B2B Sales Platform
A comprehensive solution for customer support and sales automation powered by AI.
"""

import streamlit as st
import requests
import json
import uuid
import time
from datetime import datetime
from typing import Dict, List, Optional

# Import user-friendly components
try:
    from .user_feedback import (
        safe_execute, with_loading, create_feature_card, create_info_panel,
        create_quick_actions_panel, create_notification_system, add_notification
    )
except ImportError:
    from user_feedback import (
        safe_execute, with_loading, create_feature_card, create_info_panel,
        create_quick_actions_panel, create_notification_system, add_notification
    )
try:
    from .package_manager import package_manager_page
    from .llm_features import llm_features_page
    from .dashboard import create_dashboard_page
    from .themes import apply_custom_theming
    from .help_system import apply_help_system
    from .b2b_chat import create_b2b_chat_interface
    from .b2b_dashboard import create_b2b_sales_dashboard
    from .b2b_crm import create_crm_interface
    from .b2b_email import create_email_campaign_interface
    from .b2b_analytics import create_sales_analytics_interface
    from .b2b_knowledge import create_sales_knowledge_interface
    from .b2b_scoring import create_lead_scoring_interface
    from .b2b_products import create_product_management_interface
    from .b2b_sales_processing import create_sales_processing_interface
    from .b2b_automation import create_workflow_automation_interface
    from .b2b_reports import create_reporting_dashboard
    from .styles import (
        load_custom_css, create_custom_header, create_metric_card, 
        create_feature_card, create_status_indicator, create_alert,
        create_chat_bubble, create_loading_indicator
    )
except ImportError:
    # Fallback for direct execution
    from package_manager import package_manager_page
    from llm_features import llm_features_page
    from dashboard import create_dashboard_page
    from themes import apply_custom_theming
    from help_system import apply_help_system
    from b2b_chat import create_b2b_chat_interface
    from b2b_dashboard import create_b2b_sales_dashboard
    from b2b_crm import create_crm_interface
    from b2b_email import create_email_campaign_interface
    from b2b_analytics import create_sales_analytics_interface
    from b2b_knowledge import create_sales_knowledge_interface
    from b2b_scoring import create_lead_scoring_interface
    from b2b_products import create_product_management_interface
    from b2b_sales_processing import create_sales_processing_interface
    from b2b_automation import create_workflow_automation_interface
    from b2b_reports import create_reporting_dashboard
    from styles import (
        load_custom_css, create_custom_header, create_metric_card, 
        create_feature_card, create_status_indicator, create_alert,
        create_chat_bubble, create_loading_indicator
    )

# Page configuration
st.set_page_config(
    page_title="AI Business Assistant",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://docs.streamlit.io/',
        'Report a bug': None,
        'About': "# AI Business Assistant\nIntelligent Customer Service & B2B Sales Platform\n\nPowered by AI technology for modern business automation."
    }
)

# API base URL
API_BASE_URL = "http://localhost:8000/api/v1"

def create_welcome_screen(mode: str):
    """Create an interactive welcome screen for new users."""
    
    if mode == "B2B Sales":
        st.markdown("""
        <div style="text-align: center; padding: 3rem 1rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    border-radius: 20px; margin: 2rem 0; color: white;">
            <h1 style="margin: 0 0 1rem 0; font-size: 2.5rem;">🚀 Welcome to B2B Sales Hub</h1>
            <p style="font-size: 1.2rem; margin: 0 0 2rem 0; opacity: 0.9;">
                Your AI-powered sales acceleration platform
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Quick actions for B2B sales
        st.markdown("### 🎯 Get Started Quickly")
        
        actions = [
            {"label": "💬 Start Sales Chat", "help": "Begin an AI-powered sales conversation", "key": "quick_chat"},
            {"label": "👥 View CRM", "help": "Access your customer database", "key": "quick_crm"},
            {"label": "📊 Check Pipeline", "help": "Review your sales pipeline", "key": "quick_pipeline"},
            {"label": "🎯 Score Leads", "help": "Intelligent lead qualification", "key": "quick_scoring"}
        ]
        
        results = create_quick_actions_panel(actions, "")
        
        # Handle quick action clicks
        if results.get("quick_chat"):
            st.session_state.selected_page = "💬 Sales Chat"
            st.rerun()
        elif results.get("quick_crm"):
            st.session_state.selected_page = "👥 CRM"
            st.rerun()
        elif results.get("quick_pipeline"):
            st.session_state.selected_page = "📊 Dashboard"
            st.rerun()
        elif results.get("quick_scoring"):
            st.session_state.selected_page = "🎯 Lead Scoring"
            st.rerun()
        
        # Feature highlights
        st.markdown("### ✨ What You Can Do")
        
        col1, col2 = st.columns(2)
        
        with col1:
            create_feature_card("CRM Management", "Manage prospects, companies, and deals in one place", "👥", "available")
            create_feature_card("Email Campaigns", "Automated email sequences and templates", "📧", "available")
        
        with col2:
            create_feature_card("Lead Scoring", "AI-powered lead qualification and prioritization", "🎯", "available")
            create_feature_card("Sales Analytics", "Advanced reporting and forecasting", "📈", "available")
    
    else:
        # Customer Service mode
        st.markdown("""
        <div style="text-align: center; padding: 3rem 1rem; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); 
                    border-radius: 20px; margin: 2rem 0; color: white;">
            <h1 style="margin: 0 0 1rem 0; font-size: 2.5rem;">🤖 AI Customer Support</h1>
            <p style="font-size: 1.2rem; margin: 0 0 2rem 0; opacity: 0.9;">
                Intelligent customer service powered by AI
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Sample conversation starters
        st.markdown("### 💬 Try These Conversation Starters")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🔑 'I forgot my password'", use_container_width=True, key="starter1"):
                st.session_state.messages = [{"role": "user", "content": "I forgot my password", "timestamp": datetime.now().isoformat()}]
                st.rerun()
            
            if st.button("📧 'I'm not receiving emails'", use_container_width=True, key="starter2"):
                st.session_state.messages = [{"role": "user", "content": "I'm not receiving emails", "timestamp": datetime.now().isoformat()}]
                st.rerun()
        
        with col2:
            if st.button("💳 'Question about billing'", use_container_width=True, key="starter3"):
                st.session_state.messages = [{"role": "user", "content": "I have a question about my billing", "timestamp": datetime.now().isoformat()}]
                st.rerun()
            
            if st.button("🛠️ 'Technical support needed'", use_container_width=True, key="starter4"):
                st.session_state.messages = [{"role": "user", "content": "I need technical support", "timestamp": datetime.now().isoformat()}]
                st.rerun()
        
        # Feature info
        create_info_panel(
            "How It Works", 
            "Our AI assistant can help with common questions, troubleshooting, and connecting you with human agents when needed. Just type your question below!",
            "tip"
        )

def analytics_dashboard():
    """Enhanced analytics dashboard page."""
    load_custom_css()
    
    create_custom_header(
        "Analytics Dashboard", 
        "Monitor AI agent performance, conversations, and user interactions",
        "📊"
    )
    
    # Key metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        create_metric_card("Total Conversations", "156", "💬", "+12 today")
    
    with col2:
        create_metric_card("Messages Processed", "2,847", "📨", "+89 today")
    
    with col3:
        create_metric_card("Avg Response Time", "1.2s", "⚡", "-0.3s")
    
    with col4:
        create_metric_card("Satisfaction Score", "4.8/5", "⭐", "+0.2")
    
    # Charts and analytics
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📈 Usage Trends")
        
        # Placeholder for chart - you can integrate with plotly/matplotlib
        chart_data = {
            'Day': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            'Messages': [45, 67, 89, 156, 234, 123, 89],
            'Conversations': [12, 18, 25, 42, 67, 34, 23]
        }
        st.line_chart(chart_data)
        
        st.subheader("🎯 Intent Distribution")
        intent_data = {
            'Technical Support': 35,
            'Billing Questions': 25,
            'General Inquiry': 20,
            'Account Issues': 15,
            'Other': 5
        }
        st.bar_chart(intent_data)
    
    with col2:
        st.subheader("😊 Sentiment Analysis")
        
        sentiment_metrics = [
            ("Positive", "68%", "🟢"),
            ("Neutral", "22%", "🟡"),
            ("Negative", "10%", "🔴")
        ]
        
        for sentiment, percentage, icon in sentiment_metrics:
            st.markdown(f"""
            <div style="background: white; padding: 1rem; border-radius: 10px; 
                        margin: 0.5rem 0; border-left: 4px solid #667eea;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span>{icon} {sentiment}</span>
                    <strong>{percentage}</strong>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        st.subheader("🔥 Popular Topics")
        topics = [
            "Password Reset",
            "Billing Issues", 
            "Account Setup",
            "Feature Questions",
            "Bug Reports"
        ]
        
        for i, topic in enumerate(topics, 1):
            st.markdown(f"**{i}.** {topic}")
    
    # Real-time activity
    st.subheader("� Real-time Activity")
    
    activity_col1, activity_col2 = st.columns([3, 1])
    
    with activity_col1:
        st.markdown("""
        <div style="background: #f8f9fa; padding: 1rem; border-radius: 10px; height: 200px; overflow-y: auto;">
            <div style="margin: 0.5rem 0;">🟢 <strong>User123</strong> started conversation - <em>2 minutes ago</em></div>
            <div style="margin: 0.5rem 0;">💬 <strong>Agent AI</strong> resolved billing issue - <em>5 minutes ago</em></div>
            <div style="margin: 0.5rem 0;">🟡 <strong>User456</strong> escalated to human - <em>8 minutes ago</em></div>
            <div style="margin: 0.5rem 0;">✅ <strong>User789</strong> marked satisfied - <em>12 minutes ago</em></div>
            <div style="margin: 0.5rem 0;">🟢 <strong>User101</strong> started conversation - <em>15 minutes ago</em></div>
        </div>
        """, unsafe_allow_html=True)
    
    with activity_col2:
        st.markdown("**System Status**")
        create_status_indicator("online", "API Server")
        create_status_indicator("online", "Database")
        create_status_indicator("online", "AI Model")
        create_status_indicator("warning", "Cache (90% full)")
        
        if st.button("🔄 Refresh Status"):
            st.rerun()

def main():
    """Enhanced main Streamlit application."""
    
    # Load custom CSS, theming, and help system
    load_custom_css()
    theme_colors = apply_custom_theming()
    apply_help_system()
    
    # Display notifications at the top
    create_notification_system()
    
    # Enhanced sidebar navigation
    with st.sidebar:
        # Welcome section with improved design
        st.markdown("""
        <div style="text-align: center; padding: 1.2rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    border-radius: 15px; margin-bottom: 1rem; box-shadow: 0 4px 15px rgba(0,0,0,0.1);">
            <h2 style="color: white; margin: 0; font-size: 1.5rem;">🚀 AI Business Assistant</h2>
            <p style="color: rgba(255,255,255,0.9); margin: 0; font-size: 0.9rem;">Your intelligent business companion</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Mode selector with improved UI
        st.markdown("### 🎯 Choose Your Experience")
        
        # Initialize mode if not set
        if "mode" not in st.session_state:
            st.session_state.mode = "Customer Service"
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button(
                "�\n**Customer Service**\n*Support & Help*", 
                use_container_width=True,
                help="Handle customer inquiries, support tickets, and service automation",
                type="primary" if st.session_state.mode == "Customer Service" else "secondary"
            ):
                st.session_state.mode = "Customer Service"
                st.rerun()
        
        with col2:
            if st.button(
                "💼\n**B2B Sales**\n*CRM & Pipeline*", 
                use_container_width=True,
                help="Manage leads, pipeline, CRM, and sales automation",
                type="primary" if st.session_state.mode == "B2B Sales" else "secondary"
            ):
                st.session_state.mode = "B2B Sales"
                st.rerun()
        
        mode = st.session_state.mode
        
        # Display current mode with better styling
        if mode == "B2B Sales":
            st.markdown(f"""
            <div style="background: #10b981; color: white; padding: 0.5rem; border-radius: 8px; text-align: center; margin: 1rem 0;">
                <strong>✅ {mode} Mode Active</strong>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style="background: #3b82f6; color: white; padding: 0.5rem; border-radius: 8px; text-align: center; margin: 1rem 0;">
                <strong>ℹ️ {mode} Mode Active</strong>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Navigation with better styling based on mode
        if mode == "B2B Sales":
            pages = {
                "💬 Sales Chat": "b2b_chat",
                "📊 Sales Dashboard": "b2b_dashboard", 
                "👥 CRM": "b2b_crm",
                "🎯 Lead Scoring": "b2b_scoring",
                "📦 Product Catalog": "b2b_products",
                "💰 Sales Processing": "b2b_sales_processing",
                "� Workflow Automation": "b2b_automation",
                "📊 Reports & Analytics": "b2b_reports",
                "📧 Email Campaigns": "b2b_email",
                "📚 Knowledge Base": "b2b_knowledge",
                "🎨 Theme Settings": "themes",
                "❓ Help & Tutorials": "help"
            }
        else:
            pages = {
                "🤖 Chat Interface": "chat",
                "📊 Enhanced Dashboard": "dashboard",
                "🧠 Advanced LLM Features": "llm",
                "🐍 Package Manager": "packages",
                "📊 Basic Analytics": "analytics"
            }
        
        # Initialize selected page if not set
        if "selected_page" not in st.session_state:
            if mode == "B2B Sales":
                st.session_state.selected_page = "💬 Sales Chat"
            else:
                st.session_state.selected_page = "🤖 Chat Interface"
        
        selected_page = st.selectbox(
            "🧭 Choose Your Tool:",
            list(pages.keys()),
            index=list(pages.keys()).index(st.session_state.selected_page) if st.session_state.selected_page in pages.keys() else 0,
            help=f"Navigate to different {mode.lower()} tools and features"
        )
        
        st.session_state.selected_page = selected_page
        
        st.markdown("---")
        
        # Quick stats in sidebar with better formatting
        if mode == "B2B Sales":
            st.markdown("""
            <div style="background: linear-gradient(45deg, #f093fb 0%, #f5576c 100%); 
                        padding: 1rem; border-radius: 10px; color: white;">
                <h4 style="margin: 0; text-align: center;">� Sales Metrics</h4>
                <div style="margin-top: 0.5rem;">
                    <div>💰 Pipeline: <strong>$2.4M</strong></div>
                    <div>🎯 Conversion: <strong>24.8%</strong></div>
                    <div>🔥 Hot Leads: <strong>12</strong></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="background: linear-gradient(45deg, #4facfe 0%, #00f2fe 100%); 
                        padding: 1rem; border-radius: 10px; color: white;">
                <h4 style="margin: 0; text-align: center;">📊 Support Metrics</h4>
                <div style="margin-top: 0.5rem;">
                    <div>💬 Active Chats: <strong>3</strong></div>
                    <div>⚡ Avg Response: <strong>1.2s</strong></div>
                    <div>😊 Satisfaction: <strong>4.8/5</strong></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # System status
        st.markdown("**⚙️ System Status**")
        create_status_indicator("online", "All Systems Operational")
    
    # Route to different pages
    if selected_page == "📊 Enhanced Dashboard":
        create_dashboard_page()
        return
    elif selected_page == "🧠 Advanced LLM Features":
        llm_features_page()
        return
    elif selected_page == "🐍 Package Manager":
        package_manager_page()
        return
    elif selected_page == "📊 Basic Analytics":
        analytics_dashboard()
        return
    elif selected_page == "💬 Sales Chat":
        create_b2b_chat_interface()
        return
    elif selected_page == "📊 Sales Dashboard":
        create_b2b_sales_dashboard()
        return
    elif selected_page == "👥 CRM":
        create_crm_interface()
        return
    elif selected_page == "🎯 Lead Scoring":
        create_lead_scoring_interface()
        return
    elif selected_page == "� Product Catalog":
        create_product_management_interface()
        return
    elif selected_page == "💰 Sales Processing":
        create_sales_processing_interface()
        return
    elif selected_page == "🔄 Workflow Automation":
        create_workflow_automation_interface()
        return
    elif selected_page == "📊 Reports & Analytics":
        create_reporting_dashboard()
        return
    elif selected_page == "�📧 Email Campaigns":
        create_email_campaign_interface()
        return
    elif selected_page == "📊 Analytics":
        create_sales_analytics_interface()
        return
    elif selected_page == " Knowledge Base":
        create_sales_knowledge_interface()
        return
    elif selected_page == "🎨 Theme Settings":
        apply_custom_theming()
        return
    elif selected_page == "❓ Help & Tutorials":
        apply_help_system()
        return
    
    # Enhanced Chat Interface (default page)
    create_custom_header(
        "AI Customer Service Agent",
        "Intelligent conversations powered by advanced AI technology"
    )
    
    # Session management (moved to main area)
    col1, col2 = st.columns([3, 1])
    
    with col2:
        st.markdown("**⚙️ Session Settings**")
        
        # Session management
        if "session_id" not in st.session_state:
            st.session_state.session_id = str(uuid.uuid4())
        
        session_display = st.session_state.session_id[:8] + "..."
        st.markdown(f"**Session:** `{session_display}`")
        
        if st.button("🔄 New Conversation", use_container_width=True):
            st.session_state.session_id = str(uuid.uuid4())
            st.session_state.messages = []
            create_alert("Started new conversation!", "success")
            st.rerun()
        
        # API Status with better styling
        st.markdown("**🔌 API Status**")
        # Cache API status to avoid frequent requests
        @st.cache_data(ttl=30)  # Cache for 30 seconds
        def check_api_status():
            try:
                response = requests.get(f"{API_BASE_URL.replace('/api/v1', '')}/health", timeout=5)
                return response.status_code == 200
            except:
                return False
        
        if check_api_status():
            create_status_indicator("online", "API Connected")
        else:
            create_status_indicator("offline", "API Offline")
    
    with col1:
        st.markdown("**💬 Chat Interface**")
        
        # Initialize chat messages
        if "messages" not in st.session_state:
            st.session_state.messages = []
        
        # Chat container with custom styling
        st.markdown("""
        <div class="chat-container" id="chat-messages">
        """, unsafe_allow_html=True)
        
        # Display chat messages with custom bubbles
        if not st.session_state.messages:
            # Welcome screen with better design
            create_welcome_screen(mode)
        else:
            for message in st.session_state.messages:
                timestamp = message.get("timestamp", "")
                if timestamp:
                    try:
                        from datetime import datetime
                        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                        timestamp = dt.strftime("%H:%M")
                    except:
                        timestamp = ""
                
                create_chat_bubble(message["content"], message["role"], timestamp)
                
                # Show metadata in expandable section
                if "metadata" in message and message["metadata"]:
                    with st.expander(f"📊 Message Analytics", expanded=False):
                        metadata = message["metadata"]
                        
                        col_meta1, col_meta2, col_meta3 = st.columns(3)
                        
                        with col_meta1:
                            if metadata.get("intent"):
                                st.markdown(f"**Intent:** {metadata['intent']}")
                        
                        with col_meta2:
                            if metadata.get("sentiment"):
                                sentiment_emoji = {"positive": "😊", "negative": "😟", "neutral": "😐"}
                                emoji = sentiment_emoji.get(metadata["sentiment"], "😐")
                                st.markdown(f"**Sentiment:** {emoji} {metadata['sentiment']}")
                        
                        with col_meta3:
                            if metadata.get("confidence"):
                                conf_pct = f"{metadata['confidence'] * 100:.1f}%"
                                st.markdown(f"**Confidence:** {conf_pct}")
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    # Enhanced chat input with better UX
    st.markdown("---")
    
    # Input area with improved styling
    col_input1, col_input2 = st.columns([5, 1])
    
    with col_input1:
        prompt = st.text_input(
            "💬 Type your message:",
            placeholder="Ask a question, report an issue, or get help...",
            key="chat_input",
            label_visibility="visible"
        )
    
    with col_input2:
        st.markdown("<br>", unsafe_allow_html=True)  # Spacing
        send_button = st.button("📤 Send", use_container_width=True)
    
    # Process message when sent
    if (prompt and send_button) or (prompt and st.session_state.get("enter_pressed")):
        # Reset enter pressed flag
        st.session_state.enter_pressed = False
        
        # Add user message to chat
        st.session_state.messages.append({
            "role": "user", 
            "content": prompt,
            "timestamp": datetime.now().isoformat()
        })
        
        # Use safe execution with user-friendly error handling
        def process_message():
            with st.spinner("🤖 AI is thinking..."):
                response = requests.post(
                    f"{API_BASE_URL}/chat",
                    json={
                        "message": prompt,
                        "session_id": st.session_state.session_id
                    },
                    timeout=30
                )
                
                if response.status_code == 200:
                    data = response.json()
                    ai_message = data["message"]
                    
                    # Add AI response to chat
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": ai_message,
                        "metadata": {
                            "intent": data.get("intent"),
                            "sentiment": data.get("sentiment"),
                            "confidence": data.get("confidence")
                        },
                        "timestamp": datetime.now().isoformat()
                    })
                    
                    add_notification("Message sent successfully!", "success")
                else:
                    # Provide fallback response when API fails
                    fallback_message = """
                    I'm sorry, I'm having trouble connecting to my AI services right now. 
                    
                    **What you can do:**
                    - Try again in a moment
                    - Check that the backend API is running
                    - Use the other tools in the sidebar
                    
                    **For immediate help:**
                    - Browse the Knowledge Base
                    - Check the Help section
                    - Contact support directly
                    """
                    
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": fallback_message,
                        "metadata": {"type": "fallback"},
                        "timestamp": datetime.now().isoformat()
                    })
                    
                    add_notification(f"API temporarily unavailable (Status: {response.status_code})", "warning")
        
        # Execute with error handling
        safe_execute(
            process_message,
            "Unable to send your message",
            show_details=False
        )
        
        # Clear input and rerun
        st.session_state.chat_input = ""
        st.rerun()
    
    # Enhanced analytics and tools section
    st.markdown("---")
    
    analytics_col1, analytics_col2, analytics_col3 = st.columns([1, 1, 1])
    
    with analytics_col1:
        st.markdown("**💭 Sentiment Analysis**")
        
        if st.session_state.messages:
            user_messages = [msg for msg in st.session_state.messages if msg["role"] == "user"]
            
            if user_messages:
                latest_message = user_messages[-1]["content"]
                
                try:
                    sentiment_response = requests.get(
                        f"{API_BASE_URL}/sentiment/{latest_message}",
                        timeout=10
                    )
                    
                    if sentiment_response.status_code == 200:
                        sentiment_data = sentiment_response.json()
                        sentiment = sentiment_data["sentiment"]
                        confidence = sentiment_data["confidence"]
                        
                        sentiment_colors = {
                            "positive": ("#28a745", "�"),
                            "negative": ("#dc3545", "😟"),
                            "neutral": ("#ffc107", "�")
                        }
                        
                        color, emoji = sentiment_colors.get(sentiment, ("#6c757d", "😐"))
                        
                        st.markdown(f"""
                        <div style="padding: 1rem; background: white; border-radius: 10px; 
                                    border-left: 4px solid {color}; margin: 0.5rem 0;">
                            <div style="display: flex; justify-content: between; align-items: center;">
                                <span>{emoji} <strong>{sentiment.title()}</strong></span>
                                <span style="margin-left: auto; color: {color};">{confidence:.1%}</span>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Display top emotions
                        if "emotions" in sentiment_data and sentiment_data["emotions"]:
                            st.markdown("**Top Emotions:**")
                            emotions = sorted(sentiment_data["emotions"].items(), 
                                           key=lambda x: x[1], reverse=True)[:3]
                            for emotion, score in emotions:
                                st.markdown(f"• {emotion.title()}: {score:.2f}")
                    
                except Exception as e:
                    create_alert("Sentiment analysis unavailable", "warning")
        else:
            st.markdown("*Start a conversation to see sentiment analysis*")
    
    with analytics_col2:
        st.markdown("**📚 Quick Actions**")
        
        # Knowledge base quick add
        if st.button("➕ Add Knowledge", use_container_width=True):
            st.session_state.show_kb_form = not st.session_state.get("show_kb_form", False)
        
        if st.session_state.get("show_kb_form", False):
            with st.form("kb_form"):
                knowledge_content = st.text_area("Content", height=100)
                knowledge_category = st.selectbox(
                    "Category", 
                    ["general", "technical", "billing", "account", "support"]
                )
                
                if st.form_submit_button("💾 Save Knowledge"):
                    try:
                        response = requests.post(
                            f"{API_BASE_URL}/knowledge",
                            json={
                                "content": knowledge_content,
                                "metadata": {"category": knowledge_category}
                            },
                            timeout=10
                        )
                        
                        if response.status_code == 200:
                            create_alert("Knowledge added successfully!", "success")
                            st.session_state.show_kb_form = False
                        else:
                            create_alert("Failed to add knowledge", "error")
                            
                    except Exception as e:
                        create_alert(f"Error: {str(e)}", "error")
        
        # Export conversation
        if st.session_state.messages and st.button("📥 Export Chat", use_container_width=True):
            chat_export = {
                "session_id": st.session_state.session_id,
                "messages": st.session_state.messages,
                "exported_at": datetime.now().isoformat()
            }
            
            st.download_button(
                "� Download JSON",
                json.dumps(chat_export, indent=2),
                f"chat_export_{st.session_state.session_id[:8]}.json",
                "application/json"
            )
    
    with analytics_col3:
        st.markdown("**📊 Session Stats**")
        
        total_messages = len(st.session_state.messages)
        user_messages = len([msg for msg in st.session_state.messages if msg["role"] == "user"])
        ai_messages = len([msg for msg in st.session_state.messages if msg["role"] == "assistant"])
        
        # Custom metrics display
        metrics_html = f"""
        <div style="background: white; padding: 1rem; border-radius: 10px;">
            <div style="margin: 0.5rem 0;">
                <span style="color: #667eea;">💬 Total Messages:</span> 
                <strong>{total_messages}</strong>
            </div>
            <div style="margin: 0.5rem 0;">
                <span style="color: #667eea;">👤 User Messages:</span> 
                <strong>{user_messages}</strong>
            </div>
            <div style="margin: 0.5rem 0;">
                <span style="color: #667eea;">🤖 AI Responses:</span> 
                <strong>{ai_messages}</strong>
            </div>
            <div style="margin: 0.5rem 0; padding-top: 0.5rem; border-top: 1px solid #eee;">
                <span style="color: #667eea;">⚡ Response Rate:</span> 
                <strong>{(ai_messages/max(user_messages,1)*100):.0f}%</strong>
            </div>
        </div>
        """
        
        st.markdown(metrics_html, unsafe_allow_html=True)
        
        # Quick tips
        if total_messages == 0:
            st.info("💡 **Tip:** Try asking about account issues, billing questions, or technical support!")
        elif total_messages < 5:
            st.info("💡 **Tip:** Use the sentiment analysis to track conversation mood!")
        else:
            st.info("💡 **Tip:** Export your conversation for future reference!")

if __name__ == "__main__":
    main()