"""
Enhanced Dashboard Components for the AI Customer Service Agent.
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import random
import numpy as np
try:
    from .styles import load_custom_css, create_custom_header, create_metric_card
except ImportError:
    from styles import load_custom_css, create_custom_header, create_metric_card

def create_dashboard_page():
    """Create an enhanced dashboard with real-time metrics and visualizations."""
    
    load_custom_css()
    
    create_custom_header(
        "AI Agent Dashboard",
        "Real-time monitoring and analytics for your AI customer service platform",
        "📊"
    )
    
    # Key Performance Indicators
    st.subheader("🎯 Key Performance Indicators")
    
    col1, col2, col3, col4 = st.columns(4)
    
    # Generate sample data (in real app, this would come from your database)
    with col1:
        create_metric_card("Active Sessions", "23", "👥", "+5 from yesterday")
    
    with col2:
        create_metric_card("Avg Response Time", "1.2s", "⚡", "-0.3s improvement")
    
    with col3:
        create_metric_card("Resolution Rate", "94.5%", "✅", "+2.1%")
    
    with col4:
        create_metric_card("Customer Satisfaction", "4.8/5", "😊", "+0.2")
    
    # Charts section
    col_chart1, col_chart2 = st.columns([2, 1])
    
    with col_chart1:
        st.subheader("📈 Conversation Trends (Last 7 Days)")
        
        # Sample data for conversation trends
        dates = [datetime.now() - timedelta(days=i) for i in range(6, -1, -1)]
        conversations = [random.randint(45, 120) for _ in range(7)]
        resolved = [random.randint(40, conv) for conv in conversations]
        
        df_trends = pd.DataFrame({
            'Date': [d.strftime('%m-%d') for d in dates],
            'Total Conversations': conversations,
            'Resolved': resolved,
            'Pending': [conv - res for conv, res in zip(conversations, resolved)]
        })
        
        # Use Streamlit's built-in line chart
        st.markdown("**Daily Conversation Volume**")
        st.line_chart(df_trends.set_index('Date')[['Total Conversations', 'Resolved']])
        
        # Additional metrics
        col_metric1, col_metric2 = st.columns(2)
        with col_metric1:
            avg_conversations = sum(conversations) / len(conversations)
            st.metric("Daily Average", f"{avg_conversations:.0f}", "+12%")
        with col_metric2:
            resolution_rate = (sum(resolved) / sum(conversations)) * 100
            st.metric("Resolution Rate", f"{resolution_rate:.1f}%", "+2.5%")
    
    with col_chart2:
        st.subheader("🎯 Intent Distribution")
        
        # Sample intent data
        intents = ['Technical Support', 'Billing', 'Account', 'General', 'Complaints']
        values = [35, 25, 20, 15, 5]
        
        st.markdown("**Customer Intent Breakdown**")
        
        # Create a visual representation using HTML/CSS bars
        for intent, value in zip(intents, values):
            st.markdown(f"""
            <div style="margin: 0.5rem 0;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="font-weight: 500;">{intent}</span>
                    <span style="font-weight: 600; color: #667eea;">{value}%</span>
                </div>
                <div style="background: #f0f0f0; border-radius: 10px; overflow: hidden; margin-top: 0.3rem;">
                    <div style="background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                                height: 8px; width: {value}%; transition: width 0.3s ease;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Show total
        st.markdown("---")
        st.metric("Total Queries", sum(values), "+8% this week")
    
    # Sentiment and Response Quality
    col_sent1, col_sent2 = st.columns(2)
    
    with col_sent1:
        st.subheader("😊 Sentiment Analysis Overview")
        
        # Sample sentiment data
        sentiments = ['Positive', 'Neutral', 'Negative']
        counts = [68, 22, 10]
        colors = ['#28a745', '#ffc107', '#dc3545']
        emojis = ['😊', '😐', '😟']
        
        st.markdown("**Customer Sentiment Distribution**")
        
        for sentiment, count, color, emoji in zip(sentiments, counts, colors, emojis):
            st.markdown(f"""
            <div style="background: white; padding: 1rem; margin: 0.5rem 0; 
                        border-radius: 10px; border-left: 4px solid {color};">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span>{emoji} <strong>{sentiment}</strong></span>
                    <span style="font-size: 1.5rem; font-weight: 600; color: {color};">{count}%</span>
                </div>
                <div style="background: #f0f0f0; border-radius: 5px; margin-top: 0.5rem; overflow: hidden;">
                    <div style="background: {color}; height: 6px; width: {count}%; transition: width 0.3s ease;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Sentiment trend
        st.markdown("---")
        st.metric("Avg Satisfaction", "4.2/5", "+0.3 this week")
    
    with col_sent2:
        st.subheader("⭐ Response Quality Metrics")
        
        # Quality metrics display
        quality_score = 8.7
        max_score = 10.0
        
        st.markdown("**Overall Quality Score**")
        
        # Create a visual gauge using HTML/CSS
        percentage = (quality_score / max_score) * 100
        
        # Determine color based on score
        if quality_score >= 8:
            gauge_color = "#28a745"
            status = "Excellent"
        elif quality_score >= 6:
            gauge_color = "#ffc107" 
            status = "Good"
        else:
            gauge_color = "#dc3545"
            status = "Needs Improvement"
        
        st.markdown(f"""
        <div style="text-align: center; padding: 2rem;">
            <div style="font-size: 3rem; font-weight: 700; color: {gauge_color}; margin-bottom: 0.5rem;">
                {quality_score}/10
            </div>
            <div style="background: #f0f0f0; border-radius: 50px; height: 20px; margin: 1rem 0; overflow: hidden;">
                <div style="background: {gauge_color}; height: 100%; width: {percentage}%; 
                            border-radius: 50px; transition: width 0.3s ease;"></div>
            </div>
            <div style="font-weight: 600; color: {gauge_color}; font-size: 1.2rem;">
                {status}
            </div>
            <div style="color: #666; font-size: 0.9rem; margin-top: 0.5rem;">
                +0.2 improvement from last week
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Quality breakdown
        quality_metrics = [
            ("Relevance", 8.9),
            ("Helpfulness", 8.6),
            ("Tone", 8.5),
            ("Completeness", 8.8)
        ]
        
        for metric, score in quality_metrics:
            st.markdown(f"**{metric}:** {score}/10")
    
    # Real-time activity feed
    st.subheader("🔄 Real-time Activity Feed")
    
    activity_col1, activity_col2 = st.columns([2, 1])
    
    with activity_col1:
        # Sample activity data
        activities = [
            {"time": "2 min ago", "event": "New conversation started", "user": "User_789", "status": "active"},
            {"time": "5 min ago", "event": "Billing issue resolved", "user": "User_456", "status": "resolved"},
            {"time": "8 min ago", "event": "Escalated to human agent", "user": "User_123", "status": "escalated"},
            {"time": "12 min ago", "event": "Password reset completed", "user": "User_321", "status": "resolved"},
            {"time": "15 min ago", "event": "Technical support query", "user": "User_654", "status": "active"},
        ]
        
        st.markdown("""
        <div style="background: #f8f9fa; padding: 1rem; border-radius: 10px; height: 300px; overflow-y: auto;">
        """, unsafe_allow_html=True)
        
        for activity in activities:
            status_color = {
                "active": "#007bff",
                "resolved": "#28a745", 
                "escalated": "#ffc107"
            }.get(activity["status"], "#6c757d")
            
            st.markdown(f"""
            <div style="margin: 0.8rem 0; padding: 0.8rem; background: white; border-radius: 8px; border-left: 4px solid {status_color};">
                <div style="display: flex; justify-content: between; align-items: center;">
                    <strong>{activity["event"]}</strong>
                    <small style="color: #666; margin-left: auto;">{activity["time"]}</small>
                </div>
                <div style="color: #666; font-size: 0.9rem; margin-top: 0.3rem;">
                    👤 {activity["user"]} • Status: {activity["status"].title()}
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    with activity_col2:
        st.markdown("**🔧 System Health**")
        
        # System status indicators
        systems = [
            {"name": "API Server", "status": "online", "uptime": "99.9%"},
            {"name": "Database", "status": "online", "uptime": "99.8%"},
            {"name": "AI Model", "status": "online", "uptime": "99.7%"},
            {"name": "Cache", "status": "warning", "uptime": "98.2%"},
        ]
        
        for system in systems:
            status_color = {
                "online": "#28a745",
                "warning": "#ffc107",
                "offline": "#dc3545"
            }.get(system["status"], "#6c757d")
            
            status_icon = {
                "online": "🟢",
                "warning": "🟡", 
                "offline": "🔴"
            }.get(system["status"], "⚪")
            
            st.markdown(f"""
            <div style="background: white; padding: 0.8rem; border-radius: 8px; margin: 0.5rem 0; border-left: 3px solid {status_color};">
                <div style="display: flex; justify-content: between; align-items: center;">
                    <span>{status_icon} <strong>{system["name"]}</strong></span>
                </div>
                <div style="color: #666; font-size: 0.8rem; margin-top: 0.3rem;">
                    Uptime: {system["uptime"]}
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Quick actions
        st.markdown("**⚡ Quick Actions**")
        
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.rerun()
        
        if st.button("📊 Export Report", use_container_width=True):
            st.info("Report export feature coming soon!")
        
        if st.button("⚙️ System Settings", use_container_width=True):
            st.info("Settings panel coming soon!")

if __name__ == "__main__":
    create_dashboard_page()