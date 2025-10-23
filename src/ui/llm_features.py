"""
Enhanced Advanced LLM Features Interface for the AI Customer Service Agent.
"""

import streamlit as st
import requests
import json
from datetime import datetime
try:
    from .styles import (
        load_custom_css, create_custom_header, create_metric_card,
        create_alert, create_loading_indicator, create_feature_card
    )
except ImportError:
    from styles import (
        load_custom_css, create_custom_header, create_metric_card,
        create_alert, create_loading_indicator, create_feature_card
    )

# API base URL
API_BASE_URL = "http://localhost:8000/api/v1"

def llm_features_page():
    """Enhanced advanced LLM features demonstration page."""
    
    # Load custom CSS
    load_custom_css()
    
    create_custom_header(
        "Advanced LLM Features",
        "Explore powerful AI capabilities for enhanced customer service",
        "🧠"
    )
    
    # Feature overview cards
    st.subheader("🚀 Available Features")
    
    feature_col1, feature_col2, feature_col3 = st.columns(3)
    
    with feature_col1:
        create_feature_card(
            "Information Extraction",
            "Extract entities, sentiment, and key data from customer messages using advanced NLP",
            "🔍"
        )
    
    with feature_col2:
        create_feature_card(
            "Quality Assessment",
            "Evaluate AI response quality and get suggestions for improvement",
            "⭐"
        )
    
    with feature_col3:
        create_feature_card(
            "Conversation Analytics",
            "Generate summaries and insights from customer conversations",
            "📊"
        )
    
    # Enhanced tabs for different LLM features
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🔍 Information Extraction", 
        "❓ Smart Questions", 
        "📝 Conversation Summary",
        "⭐ Quality Assessment",
        "🌍 Multi-language"
    ])
    
    with tab1:
        st.header("🔍 Key Information Extraction")
        st.markdown("Extract entities, sentiment, urgency, and categories from customer messages using LLM.")
        
        # Input section
        sample_messages = [
            "I'm having trouble with my payment method and my subscription expired yesterday. This is urgent!",
            "The login feature has been broken for 3 days and I can't access my account. Very frustrated!",
            "Thank you so much for helping me yesterday. The issue is completely resolved now.",
            "How do I change my password? I forgot it and need to access my account for work."
        ]
        
        selected_sample = st.selectbox("Try a sample message:", [""] + sample_messages)
        
        user_input = st.text_area(
            "Enter customer message:",
            value=selected_sample,
            height=100,
            placeholder="Type or paste a customer message here..."
        )
        
        if st.button("🔍 Extract Information") and user_input:
            with st.spinner("Analyzing message..."):
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/llm/extract-info",
                        json={"message": user_input},
                        timeout=30
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        # Display results in columns
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.subheader("📊 Analysis Results")
                            
                            # Sentiment with color coding
                            sentiment = data.get("sentiment", "neutral")
                            sentiment_colors = {
                                "positive": "🟢",
                                "negative": "🔴",
                                "neutral": "🟡"
                            }
                            st.write(f"**Sentiment:** {sentiment_colors.get(sentiment, '⚪')} {sentiment.title()}")
                            
                            # Urgency with priority indicators
                            urgency = data.get("urgency", "medium")
                            urgency_icons = {
                                "low": "🟢",
                                "medium": "🟡", 
                                "high": "🔴"
                            }
                            st.write(f"**Urgency:** {urgency_icons.get(urgency, '⚪')} {urgency.title()}")
                            
                            st.write(f"**Category:** {data.get('category', 'N/A').title()}")
                        
                        with col2:
                            st.subheader("🏷️ Extracted Data")
                            
                            # Entities
                            entities = data.get("entities", [])
                            if entities:
                                st.write("**Entities:**")
                                for entity in entities:
                                    st.write(f"• {entity}")
                            else:
                                st.write("**Entities:** None found")
                            
                            # Keywords
                            keywords = data.get("keywords", [])
                            if keywords:
                                st.write("**Keywords:**")
                                st.write(", ".join(keywords))
                            
                        # Full JSON for developers
                        with st.expander("🔧 Full API Response"):
                            st.json(data)
                    
                    else:
                        st.error(f"API Error: {response.status_code}")
                        
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    with tab2:
        st.header("❓ Smart Follow-up Questions")
        st.markdown("Generate relevant follow-up questions to better understand customer needs.")
        
        # Input section
        message_input = st.text_area(
            "Customer Message:",
            placeholder="Enter a customer message to generate follow-up questions...",
            height=100
        )
        
        context_input = st.text_area(
            "Additional Context (optional):",
            placeholder="Any additional context about the customer or situation...",
            height=60
        )
        
        if st.button("❓ Generate Questions") and message_input:
            with st.spinner("Generating follow-up questions..."):
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/llm/follow-up-questions",
                        json={
                            "message": message_input,
                            "context": context_input
                        },
                        timeout=30
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        questions = data.get("follow_up_questions", [])
                        
                        if questions:
                            st.subheader("💡 Suggested Follow-up Questions:")
                            for i, question in enumerate(questions, 1):
                                st.write(f"**{i}.** {question}")
                        else:
                            st.info("No follow-up questions generated.")
                    
                    else:
                        st.error(f"API Error: {response.status_code}")
                        
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    with tab3:
        st.header("📝 Conversation Summarization")
        st.markdown("Generate concise summaries of customer conversations.")
        
        # Sample conversation for demo
        if st.button("📋 Load Sample Conversation"):
            sample_conversation = [
                {"role": "user", "content": "Hi, I'm having trouble logging into my account"},
                {"role": "assistant", "content": "I'd be happy to help you with login issues. Can you tell me what happens when you try to log in?"},
                {"role": "user", "content": "It says my password is incorrect, but I'm sure I'm typing it right"},
                {"role": "assistant", "content": "Let's try resetting your password. I can send a reset link to your email address. What's the email associated with your account?"},
                {"role": "user", "content": "It's john.doe@email.com"},
                {"role": "assistant", "content": "Perfect! I've sent a password reset link to john.doe@email.com. Please check your email and follow the instructions. The link will be valid for 24 hours."},
                {"role": "user", "content": "Got it! Thank you so much for your help"}
            ]
            
            st.session_state.conversation_messages = sample_conversation
        
        # Conversation input
        if "conversation_messages" not in st.session_state:
            st.session_state.conversation_messages = []
        
        st.subheader("💬 Conversation Messages")
        
        # Add new message
        col1, col2, col3 = st.columns([2, 2, 1])
        with col1:
            new_role = st.selectbox("Role:", ["user", "assistant"])
        with col2:
            new_message = st.text_input("Message:")
        with col3:
            st.write("")  # Spacing
            if st.button("➕ Add"):
                if new_message:
                    st.session_state.conversation_messages.append({
                        "role": new_role,
                        "content": new_message
                    })
                    st.rerun()
        
        # Display current conversation
        if st.session_state.conversation_messages:
            for i, msg in enumerate(st.session_state.conversation_messages):
                col1, col2 = st.columns([1, 10])
                with col1:
                    if st.button("🗑️", key=f"del_{i}"):
                        st.session_state.conversation_messages.pop(i)
                        st.rerun()
                with col2:
                    role_icon = "👤" if msg["role"] == "user" else "🤖"
                    st.write(f"{role_icon} **{msg['role'].title()}:** {msg['content']}")
            
            # Generate summary
            if st.button("📝 Generate Summary"):
                with st.spinner("Creating conversation summary..."):
                    try:
                        response = requests.post(
                            f"{API_BASE_URL}/llm/summarize-conversation",
                            json={"messages": st.session_state.conversation_messages},
                            timeout=30
                        )
                        
                        if response.status_code == 200:
                            data = response.json()
                            summary = data.get("summary", "")
                            
                            st.subheader("📋 Conversation Summary")
                            st.write(summary)
                        
                        else:
                            st.error(f"API Error: {response.status_code}")
                            
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
        
        # Clear conversation
        if st.button("🗑️ Clear Conversation"):
            st.session_state.conversation_messages = []
            st.rerun()
    
    with tab4:
        st.header("⭐ Response Quality Assessment")
        st.markdown("Evaluate AI responses for relevance, helpfulness, and professionalism.")
        
        # Input section
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("👤 User Message")
            user_msg = st.text_area(
                "Customer message:",
                height=150,
                placeholder="Enter the customer's original message..."
            )
        
        with col2:
            st.subheader("🤖 AI Response")
            ai_msg = st.text_area(
                "AI response:",
                height=150,
                placeholder="Enter the AI's response to evaluate..."
            )
        
        if st.button("⭐ Assess Quality") and user_msg and ai_msg:
            with st.spinner("Evaluating response quality..."):
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/llm/quality-check",
                        json={
                            "user_message": user_msg,
                            "ai_response": ai_msg
                        },
                        timeout=30
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        # Display metrics
                        st.subheader("📊 Quality Metrics")
                        
                        col1, col2, col3, col4 = st.columns(4)
                        
                        metrics = [
                            ("Relevance", data.get("relevance", 0)),
                            ("Helpfulness", data.get("helpfulness", 0)),
                            ("Tone", data.get("tone", 0)),
                            ("Completeness", data.get("completeness", 0))
                        ]
                        
                        for i, (metric, score) in enumerate(metrics):
                            with [col1, col2, col3, col4][i]:
                                # Color coding for scores
                                if score >= 8:
                                    color = "🟢"
                                elif score >= 6:
                                    color = "🟡"
                                else:
                                    color = "🔴"
                                
                                st.metric(metric, f"{score}/10", delta=None)
                                st.write(f"{color}")
                        
                        # Overall score
                        overall = data.get("overall_score", 0)
                        st.subheader(f"🎯 Overall Score: {overall:.1f}/10")
                        
                        # Suggestions
                        suggestions = data.get("suggestions", [])
                        if suggestions:
                            st.subheader("💡 Improvement Suggestions")
                            for suggestion in suggestions:
                                st.write(f"• {suggestion}")
                    
                    else:
                        st.error(f"API Error: {response.status_code}")
                        
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    with tab5:
        st.header("🌍 Multi-language Support")
        st.markdown("Translate messages and responses to different languages.")
        
        # Language options
        languages = {
            "Spanish": "Spanish",
            "French": "French", 
            "German": "German",
            "Italian": "Italian",
            "Portuguese": "Portuguese",
            "Japanese": "Japanese",
            "Chinese": "Chinese",
            "Korean": "Korean",
            "Arabic": "Arabic",
            "Hindi": "Hindi"
        }
        
        # Input section
        original_text = st.text_area(
            "Original Text:",
            placeholder="Enter text to translate...",
            height=100
        )
        
        target_lang = st.selectbox("Target Language:", list(languages.keys()))
        
        if st.button("🌍 Translate") and original_text:
            with st.spinner(f"Translating to {target_lang}..."):
                st.info("Translation feature coming soon! This would integrate with the LLM translation API.")
                
                # Placeholder for translation result
                st.subheader(f"📝 Translation to {target_lang}")
                st.info(f"Translation of: '{original_text[:50]}...' to {target_lang} would appear here.")

if __name__ == "__main__":
    llm_features_page()