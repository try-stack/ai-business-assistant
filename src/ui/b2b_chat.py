"""
B2B Sales Chat Interface for lead qualification and sales conversations.
"""

import streamlit as st
import requests
import json
import uuid
from datetime import datetime
from typing import Dict, List, Optional
from b2b_styles import (
    load_b2b_sales_css, create_b2b_header, create_sales_alert,
    create_sales_chat_bubble, create_sales_metric_card
)

# API base URL
API_BASE_URL = "http://localhost:8000/api/v1"

def create_b2b_chat_interface():
    """Create the B2B sales-focused chat interface."""
    
    load_b2b_sales_css()
    
    create_b2b_header(
        "AI Sales Assistant", 
        "Intelligent lead qualification, objection handling, and sales conversation support"
    )
    
    # Quick stats and controls
    col1, col2 = st.columns([3, 1])
    
    with col2:
        st.markdown("**🎯 Sales Session**")
        
        # Session management
        if "session_id" not in st.session_state:
            st.session_state.session_id = str(uuid.uuid4())
        
        session_display = st.session_state.session_id[:8] + "..."
        st.markdown(f"**Session:** `{session_display}`")
        
        # Conversation type selector
        conversation_type = st.selectbox(
            "Conversation Type",
            ["Lead Qualification", "Product Demo", "Objection Handling", "Pricing Discussion", "Follow-up Call"]
        )
        
        if st.button("🔄 New Conversation", use_container_width=True):
            st.session_state.session_id = str(uuid.uuid4())
            st.session_state.messages = []
            create_sales_alert("Started new sales conversation!", "success")
            st.rerun()
        
        # Prospect information panel
        st.markdown("---")
        st.markdown("**👤 Prospect Info**")
        
        if st.session_state.get("prospect_info"):
            info = st.session_state.prospect_info
            st.markdown(f"**Company:** {info.get('company', 'Unknown')}")
            st.markdown(f"**Contact:** {info.get('name', 'Unknown')}")
            st.markdown(f"**Industry:** {info.get('industry', 'Unknown')}")
            st.markdown(f"**Deal Size:** {info.get('deal_size', 'TBD')}")
        else:
            st.info("Prospect information will appear here during qualification")
        
        # Quick actions
        st.markdown("---")
        st.markdown("**⚡ Quick Actions**")
        
        if st.button("📋 Qualify Lead", use_container_width=True):
            qualification_questions = [
                "What's your company name and industry?",
                "What challenges are you currently facing?", 
                "What's your timeline for solving this?",
                "Who else is involved in the decision-making process?",
                "What's your budget range for this solution?"
            ]
            st.session_state.qualification_mode = True
            st.session_state.current_question = 0
            st.session_state.qualification_questions = qualification_questions
        
        if st.button("💰 Discuss Pricing", use_container_width=True):
            pricing_prompt = "I'd be happy to discuss our pricing options. Based on what you've told me about your needs, I can recommend the best package for your company. What specific features are most important to you?"
            add_agent_message(pricing_prompt)
            st.rerun()
        
        if st.button("🚀 Schedule Demo", use_container_width=True):
            demo_prompt = "Great! I'd love to show you how our solution can address your specific needs. I have some time slots available this week. Would you prefer a 30-minute overview or a more detailed 60-minute deep dive?"
            add_agent_message(demo_prompt)
            st.rerun()
        
        # API Status
        st.markdown("---")
        st.markdown("**🔌 System Status**")
        try:
            response = requests.get(f"{API_BASE_URL.replace('/api/v1', '')}/health", timeout=5)
            if response.status_code == 200:
                st.success("✅ AI Assistant Online")
            else:
                st.error("❌ AI Assistant Error")
        except:
            st.error("❌ AI Assistant Offline")
    
    with col1:
        st.markdown("**💬 Sales Conversation**")
        
        # Initialize chat messages
        if "messages" not in st.session_state:
            st.session_state.messages = []
        
        # Chat container with B2B styling
        st.markdown('<div class="sales-chat-container">', unsafe_allow_html=True)
        
        # Welcome message for new conversations
        if not st.session_state.messages:
            st.markdown("""
            <div style="text-align: center; padding: 2rem; background: white; border-radius: 15px; margin: 1rem 0;">
                <h3 style="color: #1e3c72;">👋 Welcome to AI Sales Assistant!</h3>
                <p style="color: #6b7280; margin: 1rem 0;">
                    I'm here to help you with lead qualification, objection handling, and sales conversations. 
                    Start by telling me about your prospect or asking for sales guidance.
                </p>
                <div style="background: #f0f9ff; padding: 1rem; border-radius: 10px; margin-top: 1rem;">
                    <strong style="color: #0c4a6e;">Quick Tips:</strong><br>
                    • Use "Qualify Lead" to start structured lead qualification<br>
                    • Ask about objection handling techniques<br>
                    • Request pricing guidance and negotiation strategies<br>
                    • Get help with follow-up messaging
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            # Display existing messages
            for message in st.session_state.messages:
                timestamp = message.get("timestamp", "")
                if timestamp:
                    try:
                        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                        timestamp = dt.strftime("%H:%M")
                    except:
                        timestamp = ""
                
                role = "prospect" if message["role"] == "user" else "sales-agent"
                create_sales_chat_bubble(message["content"], role, timestamp)
                
                # Show conversation insights
                if "metadata" in message and message["metadata"]:
                    with st.expander(f"🔍 Conversation Insights", expanded=False):
                        metadata = message["metadata"]
                        
                        col_meta1, col_meta2, col_meta3 = st.columns(3)
                        
                        with col_meta1:
                            if metadata.get("intent"):
                                intent_emojis = {
                                    "qualification": "📋",
                                    "objection": "⚠️",
                                    "pricing": "💰",
                                    "demo_request": "🖥️",
                                    "follow_up": "📞"
                                }
                                intent = metadata["intent"]
                                emoji = intent_emojis.get(intent, "💬")
                                st.markdown(f"**Intent:** {emoji} {intent.replace('_', ' ').title()}")
                        
                        with col_meta2:
                            if metadata.get("sentiment"):
                                sentiment_emojis = {"positive": "😊", "negative": "😟", "neutral": "😐"}
                                sentiment = metadata["sentiment"]
                                emoji = sentiment_emojis.get(sentiment, "😐")
                                st.markdown(f"**Sentiment:** {emoji} {sentiment.title()}")
                        
                        with col_meta3:
                            if metadata.get("sales_stage"):
                                stage = metadata["sales_stage"]
                                st.markdown(f"**Stage:** 🎯 {stage}")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Qualification mode handler
        if st.session_state.get("qualification_mode", False):
            current_q = st.session_state.get("current_question", 0)
            questions = st.session_state.get("qualification_questions", [])
            
            if current_q < len(questions):
                st.info(f"**Qualification Question {current_q + 1}/{len(questions)}:** {questions[current_q]}")
        
        # Enhanced chat input
        st.markdown("---")
        
        # Input area with sales-focused prompts
        col_input1, col_input2 = st.columns([5, 1])
        
        # Sample prompts for sales conversations
        if st.button("🔄 Show Sample Prompts"):
            st.session_state.show_prompts = not st.session_state.get("show_prompts", False)
        
        if st.session_state.get("show_prompts", False):
            st.markdown("**💡 Sample Sales Prompts:**")
            
            prompts = [
                "How do I handle the 'it's too expensive' objection?",
                "What questions should I ask to qualify this lead?",
                "Help me create a follow-up email for a prospect who went cold",
                "How do I present ROI to a CFO?",
                "What's the best way to handle multiple decision makers?"
            ]
            
            for prompt in prompts:
                if st.button(f"💬 {prompt}", key=f"prompt_{prompt[:20]}"):
                    process_sales_message(prompt, conversation_type)
                    st.rerun()
        
        with col_input1:
            user_input = st.text_input(
                "💬 Your message:",
                placeholder="Ask about lead qualification, objection handling, pricing strategies...",
                key="sales_chat_input",
                label_visibility="visible"
            )
        
        with col_input2:
            st.markdown("<br>", unsafe_allow_html=True)  # Spacing
            send_button = st.button("📤 Send", use_container_width=True)
        
        # Process message when sent
        if (user_input and send_button) or (user_input and st.session_state.get("enter_pressed")):
            process_sales_message(user_input, conversation_type)
            st.rerun()
        
        # Sales insights and next steps
        if st.session_state.messages:
            st.markdown("---")
            
            col_insight1, col_insight2, col_insight3 = st.columns(3)
            
            with col_insight1:
                st.markdown("**🎯 Conversation Analysis**")
                
                # Analyze conversation for sales insights
                user_messages = [msg for msg in st.session_state.messages if msg["role"] == "user"]
                total_messages = len(st.session_state.messages)
                engagement_score = min(100, len(user_messages) * 25)
                
                st.markdown(f"**Messages:** {total_messages}")
                st.markdown(f"**Engagement:** {engagement_score}%")
                
                if engagement_score > 75:
                    st.success("🔥 High engagement!")
                elif engagement_score > 50:
                    st.warning("🌟 Good engagement")
                else:
                    st.info("❄️ Building rapport")
            
            with col_insight2:
                st.markdown("**📋 Lead Scoring**")
                
                # Simple lead scoring based on conversation
                score_factors = {
                    "budget_mentioned": 25,
                    "timeline_discussed": 20,
                    "decision_maker": 20,
                    "pain_point_identified": 25,
                    "demo_interest": 10
                }
                
                total_score = 0
                conversation_text = " ".join([msg["content"].lower() for msg in st.session_state.messages])
                
                # Simple keyword detection for scoring
                if any(word in conversation_text for word in ["budget", "price", "$", "cost"]):
                    total_score += score_factors["budget_mentioned"]
                
                if any(word in conversation_text for word in ["timeline", "when", "deadline", "urgency"]):
                    total_score += score_factors["timeline_discussed"]
                
                if any(word in conversation_text for word in ["decision", "approve", "ceo", "manager"]):
                    total_score += score_factors["decision_maker"]
                
                st.markdown(f"**Lead Score:** {total_score}/100")
                
                if total_score >= 70:
                    st.success("🔥 Hot Lead")
                elif total_score >= 40:
                    st.warning("🌟 Warm Lead")
                else:
                    st.info("❄️ Cold Lead")
            
            with col_insight3:
                st.markdown("**🚀 Next Steps**")
                
                # Suggest next steps based on conversation
                if total_score >= 70:
                    st.markdown("• 📞 Schedule demo call")
                    st.markdown("• 💰 Send pricing proposal")
                    st.markdown("• 📋 Create custom proposal")
                elif total_score >= 40:
                    st.markdown("• ❓ Ask qualifying questions")
                    st.markdown("• 📧 Send case study")
                    st.markdown("• 🎯 Identify decision makers")
                else:
                    st.markdown("• 🔍 Build rapport")
                    st.markdown("• 💡 Identify pain points")
                    st.markdown("• 📈 Share value proposition")

def process_sales_message(message: str, conversation_type: str):
    """Process a sales conversation message."""
    
    # Add user message to chat
    st.session_state.messages.append({
        "role": "user", 
        "content": message,
        "timestamp": datetime.now().isoformat()
    })
    
    # Handle qualification mode
    if st.session_state.get("qualification_mode", False):
        current_q = st.session_state.get("current_question", 0)
        questions = st.session_state.get("qualification_questions", [])
        
        # Process the answer and move to next question
        st.session_state.current_question = current_q + 1
        
        if st.session_state.current_question >= len(questions):
            st.session_state.qualification_mode = False
            response = "Thank you for providing that information! Based on your answers, I can see this could be a great fit. Let me summarize what I understand about your needs and suggest the next steps."
            
            # Extract prospect info from conversation (simplified)
            st.session_state.prospect_info = {
                "company": "TechCorp Solutions",  # Would parse from conversation
                "name": "John Doe", 
                "industry": "Technology",
                "deal_size": "$50K-100K"
            }
        else:
            # Ask next qualification question
            next_question = questions[st.session_state.current_question]
            response = f"Great, thank you for that information. {next_question}"
    else:
        # Regular sales conversation processing
        try:
            # Enhanced prompt for sales context
            sales_context = f"""
            You are an expert B2B sales assistant specializing in {conversation_type.lower()}. 
            Provide helpful, actionable sales advice and responses. Consider:
            
            - Lead qualification techniques
            - Objection handling strategies  
            - Value-based selling approaches
            - Closing techniques
            - Follow-up best practices
            
            User message: {message}
            """
            
            api_response = requests.post(
                f"{API_BASE_URL}/chat",
                json={
                    "message": sales_context,
                    "session_id": st.session_state.session_id
                },
                timeout=30
            )
            
            if api_response.status_code == 200:
                data = api_response.json()
                response = data["message"]
                
                # Add sales-specific metadata
                metadata = {
                    "intent": determine_sales_intent(message),
                    "sentiment": data.get("sentiment"),
                    "confidence": data.get("confidence"),
                    "sales_stage": determine_sales_stage(message),
                    "conversation_type": conversation_type
                }
            else:
                response = "I'm experiencing some technical difficulties. Let me help you with a general sales strategy approach based on your question."
                metadata = {"intent": "general", "sales_stage": "discovery"}
                
        except Exception as e:
            response = "I'm having trouble connecting to the AI service right now. However, I can still help with general sales guidance. What specific sales challenge are you facing?"
            metadata = {"intent": "general", "sales_stage": "discovery"}
    
    # Add AI response to chat
    st.session_state.messages.append({
        "role": "assistant",
        "content": response,
        "metadata": metadata if 'metadata' in locals() else {},
        "timestamp": datetime.now().isoformat()
    })

def add_agent_message(message: str):
    """Add a message from the sales agent."""
    st.session_state.messages.append({
        "role": "assistant",
        "content": message,
        "metadata": {"intent": "guidance", "sales_stage": "active"},
        "timestamp": datetime.now().isoformat()
    })

def determine_sales_intent(message: str) -> str:
    """Determine the sales intent from the message."""
    message_lower = message.lower()
    
    if any(word in message_lower for word in ["qualify", "qualification", "questions", "discovery"]):
        return "qualification"
    elif any(word in message_lower for word in ["objection", "concern", "but", "however", "expensive", "budget"]):
        return "objection"
    elif any(word in message_lower for word in ["price", "pricing", "cost", "budget", "$"]):
        return "pricing"
    elif any(word in message_lower for word in ["demo", "presentation", "show", "see"]):
        return "demo_request"
    elif any(word in message_lower for word in ["follow up", "followup", "next steps", "schedule"]):
        return "follow_up"
    else:
        return "general"

def determine_sales_stage(message: str) -> str:
    """Determine the sales stage based on the message."""
    message_lower = message.lower()
    
    if any(word in message_lower for word in ["discovery", "qualify", "questions"]):
        return "Discovery"
    elif any(word in message_lower for word in ["demo", "presentation", "proposal"]):
        return "Presentation"
    elif any(word in message_lower for word in ["price", "negotiate", "contract"]):
        return "Negotiation"
    elif any(word in message_lower for word in ["close", "sign", "agreement"]):
        return "Closing"
    else:
        return "Prospecting"

if __name__ == "__main__":
    create_b2b_chat_interface()