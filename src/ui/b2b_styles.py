"""
B2B Sales-focused styles and components for the AI Sales Assistant.
"""

import streamlit as st

def load_b2b_sales_css():
    """Load custom CSS for B2B sales-focused styling."""
    
    css = """
    <style>
    /* Import professional fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Roboto:wght@400;500;700&display=swap');
    
    /* Global B2B Sales Theme */
    .main {
        font-family: 'Inter', sans-serif;
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    
    /* B2B Sales header */
    .b2b-header {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        margin-bottom: 2rem;
        text-align: center;
        box-shadow: 0 10px 30px rgba(30, 60, 114, 0.3);
    }
    
    .b2b-header h1 {
        margin: 0;
        font-weight: 700;
        font-size: 2.5rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    .b2b-header p {
        margin: 1rem 0 0 0;
        opacity: 0.9;
        font-size: 1.2rem;
        font-weight: 300;
    }
    
    /* Sales metric cards */
    .sales-metric-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9fb 100%);
        padding: 2rem;
        border-radius: 20px;
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
        border-left: 6px solid #1e3c72;
        margin: 1rem 0;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .sales-metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(0,0,0,0.15);
    }
    
    .sales-metric-card h3 {
        margin: 0 0 1rem 0;
        color: #1e3c72;
        font-size: 1.1rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .sales-metric-card .metric-value {
        font-size: 2.5rem;
        font-weight: 800;
        color: #2a5298;
        margin: 0;
        font-family: 'Roboto', sans-serif;
    }
    
    .sales-metric-card .metric-change {
        font-size: 1rem;
        font-weight: 500;
        margin-top: 0.5rem;
    }
    
    .metric-change.positive {
        color: #10b981;
    }
    
    .metric-change.negative {
        color: #ef4444;
    }
    
    /* Pipeline stages */
    .pipeline-stage {
        background: linear-gradient(135deg, #ffffff 0%, #f1f5f9 100%);
        border: 2px solid #e2e8f0;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        text-align: center;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .pipeline-stage::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%);
    }
    
    .pipeline-stage:hover {
        transform: scale(1.02);
        box-shadow: 0 10px 25px rgba(30, 60, 114, 0.15);
    }
    
    .pipeline-stage h4 {
        color: #1e3c72;
        font-weight: 600;
        margin: 0 0 0.5rem 0;
    }
    
    .pipeline-stage .stage-value {
        font-size: 2rem;
        font-weight: 700;
        color: #2a5298;
        margin: 0.5rem 0;
    }
    
    /* Lead cards */
    .lead-card {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.08);
        border-left: 5px solid;
        transition: transform 0.2s ease;
    }
    
    .lead-card:hover {
        transform: translateX(5px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.12);
    }
    
    .lead-card.hot {
        border-left-color: #ef4444;
    }
    
    .lead-card.warm {
        border-left-color: #f59e0b;
    }
    
    .lead-card.cold {
        border-left-color: #3b82f6;
    }
    
    .lead-card .lead-name {
        font-weight: 600;
        font-size: 1.1rem;
        color: #1f2937;
        margin-bottom: 0.5rem;
    }
    
    .lead-card .lead-company {
        color: #6b7280;
        font-weight: 500;
    }
    
    .lead-card .lead-value {
        font-weight: 700;
        color: #10b981;
        font-size: 1.1rem;
        margin-top: 0.5rem;
    }
    
    /* Sales chat styling */
    .sales-chat-container {
        background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
        border-radius: 20px;
        padding: 1.5rem;
        min-height: 500px;
        max-height: 700px;
        overflow-y: auto;
        border: 2px solid #e2e8f0;
        box-shadow: inset 0 2px 10px rgba(0,0,0,0.05);
    }
    
    .prospect-message {
        background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
        color: #1e40af;
        border: 1px solid #93c5fd;
        padding: 1rem 1.5rem;
        border-radius: 20px 20px 5px 20px;
        margin: 0.8rem 0;
        max-width: 80%;
        margin-left: auto;
        box-shadow: 0 2px 8px rgba(59, 130, 246, 0.15);
    }
    
    .sales-agent-message {
        background: linear-gradient(135deg, #ffffff 0%, #f1f5f9 100%);
        color: #1f2937;
        border: 1px solid #e2e8f0;
        padding: 1rem 1.5rem;
        border-radius: 20px 20px 20px 5px;
        margin: 0.8rem 0;
        max-width: 80%;
        margin-right: auto;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    }
    
    /* CRM integration styling */
    .crm-panel {
        background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
        border: 2px solid #0ea5e9;
        border-radius: 15px;
        padding: 2rem;
        margin: 1rem 0;
    }
    
    .crm-panel h3 {
        color: #0c4a6e;
        font-weight: 600;
        margin-bottom: 1rem;
    }
    
    /* Sales buttons */
    .sales-button {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        color: white;
        border: none;
        padding: 1rem 2rem;
        border-radius: 30px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(30, 60, 114, 0.3);
    }
    
    .sales-button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(30, 60, 114, 0.4);
        background: linear-gradient(135deg, #2a5298 0%, #1e3c72 100%);
    }
    
    /* Opportunity stages */
    .opportunity-pipeline {
        display: flex;
        justify-content: space-between;
        margin: 2rem 0;
        flex-wrap: wrap;
    }
    
    .opportunity-stage {
        background: white;
        border-radius: 12px;
        padding: 1rem;
        margin: 0.5rem;
        flex: 1;
        min-width: 150px;
        text-align: center;
        box-shadow: 0 3px 10px rgba(0,0,0,0.1);
        border-top: 4px solid #1e3c72;
    }
    
    .opportunity-stage h5 {
        color: #1e3c72;
        font-weight: 600;
        margin-bottom: 0.5rem;
        font-size: 0.9rem;
    }
    
    .opportunity-stage .stage-count {
        font-size: 1.5rem;
        font-weight: 700;
        color: #2a5298;
    }
    
    .opportunity-stage .stage-value {
        color: #10b981;
        font-weight: 600;
        font-size: 0.9rem;
    }
    
    /* Sales alerts */
    .sales-alert-success {
        background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
        border: 1px solid #10b981;
        color: #047857;
        padding: 1rem 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
        font-weight: 500;
    }
    
    .sales-alert-warning {
        background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
        border: 1px solid #f59e0b;
        color: #92400e;
        padding: 1rem 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
        font-weight: 500;
    }
    
    .sales-alert-info {
        background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
        border: 1px solid #3b82f6;
        color: #1e40af;
        padding: 1rem 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
        font-weight: 500;
    }
    
    /* Progress bars for sales metrics */
    .sales-progress-bar {
        background: #e5e7eb;
        border-radius: 10px;
        overflow: hidden;
        height: 12px;
        margin: 0.5rem 0;
    }
    
    .sales-progress-fill {
        background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%);
        height: 100%;
        border-radius: 10px;
        transition: width 0.3s ease;
    }
    
    /* Activity feed styling */
    .sales-activity {
        background: white;
        border-radius: 12px;
        padding: 1rem;
        margin: 0.5rem 0;
        border-left: 4px solid #1e3c72;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    
    .activity-time {
        color: #6b7280;
        font-size: 0.8rem;
        font-weight: 500;
    }
    
    .activity-description {
        color: #1f2937;
        font-weight: 500;
        margin: 0.3rem 0;
    }
    
    /* Custom scrollbar for sales theme */
    ::-webkit-scrollbar {
        width: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f1f5f9;
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #1e3c72 0%, #2a5298 100%);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(180deg, #2a5298 0%, #1e3c72 100%);
    }
    
    /* Hide streamlit elements for cleaner B2B look */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display: none;}
    </style>
    """
    
    st.markdown(css, unsafe_allow_html=True)

def create_b2b_header(title: str, description: str = "", icon: str = "🎯"):
    """Create a B2B sales-focused header."""
    
    header_html = f"""
    <div class="b2b-header">
        <h1>{icon} {title}</h1>
        {f"<p>{description}</p>" if description else ""}
    </div>
    """
    
    st.markdown(header_html, unsafe_allow_html=True)

def create_sales_metric_card(title: str, value: str, change: str = None, icon: str = "📊"):
    """Create a sales-focused metric card."""
    
    change_html = ""
    if change:
        change_class = "positive" if not change.startswith("-") else "negative"
        change_html = f'<div class="metric-change {change_class}">{change}</div>'
    
    card_html = f"""
    <div class="sales-metric-card">
        <h3>{icon} {title}</h3>
        <div class="metric-value">{value}</div>
        {change_html}
    </div>
    """
    
    st.markdown(card_html, unsafe_allow_html=True)

def create_pipeline_stage(stage_name: str, count: int, value: str = ""):
    """Create a pipeline stage visualization."""
    
    value_html = f'<div class="stage-value">{value}</div>' if value else ""
    
    stage_html = f"""
    <div class="pipeline-stage">
        <h4>{stage_name}</h4>
        <div class="stage-value">{count}</div>
        {value_html}
    </div>
    """
    
    st.markdown(stage_html, unsafe_allow_html=True)

def create_lead_card(name: str, company: str, value: str, temperature: str = "warm"):
    """Create a lead card with temperature indicator."""
    
    temp_icons = {
        "hot": "🔥",
        "warm": "🌟", 
        "cold": "❄️"
    }
    
    card_html = f"""
    <div class="lead-card {temperature}">
        <div class="lead-name">{temp_icons.get(temperature, "🌟")} {name}</div>
        <div class="lead-company">{company}</div>
        <div class="lead-value">{value}</div>
    </div>
    """
    
    st.markdown(card_html, unsafe_allow_html=True)

def create_sales_alert(message: str, alert_type: str = "info"):
    """Create a sales-themed alert."""
    
    icons = {
        "success": "✅",
        "warning": "⚠️",
        "info": "💡"
    }
    
    alert_html = f"""
    <div class="sales-alert-{alert_type}">
        {icons.get(alert_type, "💡")} {message}
    </div>
    """
    
    st.markdown(alert_html, unsafe_allow_html=True)

def create_sales_progress_bar(label: str, percentage: float, target: str = ""):
    """Create a sales progress bar."""
    
    target_html = f" of {target}" if target else ""
    
    progress_html = f"""
    <div style="margin: 1rem 0;">
        <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
            <span style="font-weight: 600; color: #1e3c72;">{label}</span>
            <span style="font-weight: 600; color: #2a5298;">{percentage:.1f}%{target_html}</span>
        </div>
        <div class="sales-progress-bar">
            <div class="sales-progress-fill" style="width: {percentage}%;"></div>
        </div>
    </div>
    """
    
    st.markdown(progress_html, unsafe_allow_html=True)

def create_opportunity_pipeline():
    """Create the opportunity pipeline visualization."""
    
    opportunities = [
        {"stage": "Prospecting", "count": 45, "value": "$2.1M"},
        {"stage": "Qualification", "count": 23, "value": "$1.8M"},
        {"stage": "Proposal", "count": 12, "value": "$950K"},
        {"stage": "Negotiation", "count": 8, "value": "$720K"},
        {"stage": "Closed Won", "count": 15, "value": "$1.2M"}
    ]
    
    st.markdown('<div class="opportunity-pipeline">', unsafe_allow_html=True)
    
    cols = st.columns(len(opportunities))
    
    for i, opp in enumerate(opportunities):
        with cols[i]:
            stage_html = f"""
            <div class="opportunity-stage">
                <h5>{opp["stage"]}</h5>
                <div class="stage-count">{opp["count"]}</div>
                <div class="stage-value">{opp["value"]}</div>
            </div>
            """
            st.markdown(stage_html, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

def create_sales_chat_bubble(message: str, role: str, timestamp: str = None):
    """Create a sales-focused chat bubble."""
    
    bubble_class = "prospect-message" if role == "prospect" else "sales-agent-message"
    role_icon = "👤" if role == "prospect" else "🎯"
    role_name = "Prospect" if role == "prospect" else "Sales Agent"
    
    timestamp_html = ""
    if timestamp:
        timestamp_html = f'<small style="opacity: 0.7; font-size: 0.8rem;">{timestamp}</small>'
    
    bubble_html = f"""
    <div class="{bubble_class}">
        <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
            <span style="margin-right: 0.5rem; font-size: 1.2rem;">{role_icon}</span>
            <strong style="color: inherit;">{role_name}</strong>
            <div style="margin-left: auto;">{timestamp_html}</div>
        </div>
        <div style="line-height: 1.4;">{message}</div>
    </div>
    """
    
    st.markdown(bubble_html, unsafe_allow_html=True)