"""
B2B Sales Dashboard for the AI Sales Assistant.
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import random
import time
try:
    import plotly.express as px
    import plotly.graph_objects as go
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False

from b2b_styles import (
    load_b2b_sales_css, create_b2b_header, create_sales_metric_card,
    create_pipeline_stage, create_lead_card, create_sales_alert,
    create_sales_progress_bar, create_opportunity_pipeline
)

def get_dynamic_metrics(time_period: str, team_filter: str, region_filter: str) -> dict:
    """Generate dynamic metrics based on filters."""
    
    # Base metrics with some randomization for demo
    base_revenue = 2.4
    base_pipeline = 8.7
    base_conversion = 24.8
    base_deal_size = 45
    
    # Adjust based on time period
    time_multipliers = {
        "Last 7 days": 0.25,
        "Last 30 days": 1.0,
        "Last 90 days": 3.2,
        "This Quarter": 2.8,
        "This Year": 12.5
    }
    
    multiplier = time_multipliers.get(time_period, 1.0)
    
    # Add some variance based on filters
    team_variance = random.uniform(0.8, 1.2) if team_filter != "All Teams" else 1.0
    region_variance = random.uniform(0.9, 1.1) if region_filter != "Global" else 1.0
    
    # Calculate final metrics
    final_revenue = base_revenue * multiplier * team_variance * region_variance
    final_pipeline = base_pipeline * team_variance * region_variance
    final_conversion = base_conversion * team_variance
    final_deal_size = base_deal_size * team_variance * region_variance
    
    return {
        'revenue': f"{final_revenue:.1f}M",
        'revenue_change': random.uniform(-5, 25),
        'pipeline': f"{final_pipeline:.1f}M", 
        'pipeline_change': random.uniform(-3, 18),
        'conversion': f"{final_conversion:.1f}",
        'conversion_change': random.uniform(-2, 5),
        'deal_size': f"{final_deal_size:.0f}",
        'deal_size_change': random.uniform(-8, 15)
    }

def get_pipeline_data(team_filter: str, region_filter: str) -> dict:
    """Get pipeline data for interactive charts."""
    stages = ["Prospect", "Qualified", "Proposal", "Negotiation", "Closed Won"]
    
    # Base values with some randomization
    base_values = [1200, 800, 450, 280, 150]  # In thousands
    
    # Apply filters
    multiplier = 1.0
    if team_filter != "All Teams":
        multiplier *= random.uniform(0.7, 1.3)
    if region_filter != "Global":
        multiplier *= random.uniform(0.8, 1.2)
    
    values = [int(v * multiplier) for v in base_values]
    counts = [int(v / 50) for v in values]  # Approximate deal counts
    
    return {
        'stages': stages,
        'values': values,
        'counts': counts
    }

def get_stage_details(stage: str, pipeline_data: dict) -> dict:
    """Get details for a specific pipeline stage."""
    stage_index = pipeline_data['stages'].index(stage) if stage in pipeline_data['stages'] else 0
    
    value = pipeline_data['values'][stage_index] / 1000  # Convert to millions
    count = pipeline_data['counts'][stage_index]
    avg_size = (value * 1000) / count if count > 0 else 0  # In thousands
    
    # Mock conversion rates
    conversion_rates = {"Prospect": 65.0, "Qualified": 56.0, "Proposal": 34.0, "Negotiation": 78.0, "Closed Won": 100.0}
    
    return {
        'value': value,
        'count': count,
        'avg_size': avg_size,
        'conversion': conversion_rates.get(stage, 50.0)
    }

def get_live_activities():
    """Generate live activity feed."""
    activities = [
        {
            'icon': '💰',
            'title': 'New Deal Closed',
            'description': 'Acme Corp - $125K Enterprise License',
            'time': datetime.now() - timedelta(minutes=5),
            'color': '#10b981',
            'bg_color': '#ecfdf5'
        },
        {
            'icon': '📞',
            'title': 'Call Scheduled',
            'description': 'Follow-up with TechStart Inc.',
            'time': datetime.now() - timedelta(minutes=12),
            'color': '#3b82f6',
            'bg_color': '#eff6ff'
        },
        {
            'icon': '📧',
            'title': 'Proposal Sent',
            'description': 'Manufacturing Solutions proposal to Global Industries',
            'time': datetime.now() - timedelta(minutes=18),
            'color': '#f59e0b',
            'bg_color': '#fffbeb'
        },
        {
            'icon': '🎯',
            'title': 'Lead Qualified',
            'description': 'New enterprise lead from website form',
            'time': datetime.now() - timedelta(minutes=25),
            'color': '#8b5cf6',
            'bg_color': '#f5f3ff'
        },
        {
            'icon': '🔥',
            'title': 'Hot Lead Alert',
            'description': 'InnovateTech scored 85 points',
            'time': datetime.now() - timedelta(minutes=32),
            'color': '#ef4444',
            'bg_color': '#fef2f2'
        }
    ]
    
    return activities[:4]  # Return recent activities

def create_interactive_pipeline_chart(pipeline_data):
    """Create interactive pipeline chart with Plotly."""
    if not PLOTLY_AVAILABLE:
        st.info("Install Plotly for interactive charts: pip install plotly")
        return
    
    fig = go.Figure(go.Funnel(
        y = pipeline_data['stages'],
        x = pipeline_data['values'],
        textinfo = "value+percent initial",
        texttemplate = "%{label}: $%{value}K<br>%{percentInitial}",
        hovertemplate = "<b>%{label}</b><br>" +
                       "Value: $%{value}K<br>" +
                       "Deals: %{customdata}<br>" +
                       "<extra></extra>",
        customdata = pipeline_data['counts'],
        marker = {"color": ["#3b82f6", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6"]}
    ))
    
    fig.update_layout(
        title="Sales Pipeline Funnel",
        height=400,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)

def create_interactive_lead_form():
    """Create interactive lead addition form."""
    with st.form("add_lead_form"):
        st.markdown("#### 👤 Add New Lead")
        
        col_form1, col_form2 = st.columns(2)
        
        with col_form1:
            company_name = st.text_input("Company Name*")
            contact_name = st.text_input("Contact Name*")
            email = st.text_input("Email*")
        
        with col_form2:
            phone = st.text_input("Phone")
            industry = st.selectbox("Industry", ["Technology", "Manufacturing", "Healthcare", "Finance", "Retail"])
            source = st.selectbox("Lead Source", ["Website", "LinkedIn", "Referral", "Cold Outreach", "Event"])
        
        notes = st.text_area("Notes")
        
        submitted = st.form_submit_button("➕ Add Lead")
        
        if submitted:
            if company_name and contact_name and email:
                create_sales_alert(f"Lead '{contact_name}' from '{company_name}' added successfully!", "success")
                st.session_state.show_add_lead = False
                st.rerun()
            else:
                create_sales_alert("Please fill in all required fields.", "error")

def create_goals_update_modal():
    """Create goals update modal."""
    with st.form("update_goals_form"):
        st.markdown("#### 🎯 Update Sales Goals")
        
        col_goal1, col_goal2 = st.columns(2)
        
        with col_goal1:
            monthly_revenue_goal = st.number_input("Monthly Revenue Goal ($M)", min_value=0.1, value=2.5, step=0.1)
            quarterly_deals_goal = st.number_input("Quarterly Deals Goal", min_value=1, value=150, step=1)
        
        with col_goal2:
            conversion_rate_goal = st.number_input("Conversion Rate Goal (%)", min_value=1.0, value=25.0, step=0.5)
            team_quota = st.number_input("Team Quota ($M)", min_value=0.1, value=10.0, step=0.1)
        
        submitted = st.form_submit_button("💾 Update Goals")
        
        if submitted:
            create_sales_alert("Sales goals updated successfully!", "success")
            st.session_state.show_goals_modal = False
            st.rerun()

def create_interactive_revenue_chart(time_period):
    """Create interactive revenue trend chart."""
    if not PLOTLY_AVAILABLE:
        # Fallback to Streamlit charts
        dates = pd.date_range(start='2025-01-01', periods=30, freq='D')
        revenue_data = pd.DataFrame({
            'Date': dates,
            'Revenue': [random.uniform(80000, 120000) for _ in range(30)]
        })
        st.line_chart(revenue_data.set_index('Date'))
        return
    
    # Generate sample data based on time period
    if "7 days" in time_period:
        periods = 7
        freq = 'D'
    elif "30 days" in time_period:
        periods = 30
        freq = 'D'
    else:
        periods = 12
        freq = 'M'
    
    dates = pd.date_range(start='2025-01-01', periods=periods, freq=freq)
    revenue_data = pd.DataFrame({
        'Date': dates,
        'Revenue': [random.uniform(80000, 120000) for _ in range(periods)],
        'Target': [100000] * periods
    })
    
    fig = px.line(revenue_data, x='Date', y=['Revenue', 'Target'], 
                  title=f'Revenue Trend - {time_period}',
                  labels={'value': 'Revenue ($)', 'variable': 'Metric'})
    
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

def create_interactive_performance_chart(team_filter):
    """Create interactive team performance chart."""
    teams = ["Enterprise", "Mid-Market", "SMB", "Inside Sales"] if team_filter == "All Teams" else [team_filter]
    
    performance_data = pd.DataFrame({
        'Team': teams,
        'Revenue': [random.uniform(500000, 1500000) for _ in teams],
        'Deals': [random.uniform(20, 80) for _ in teams],
        'Quota_Attainment': [random.uniform(85, 125) for _ in teams]
    })
    
    if PLOTLY_AVAILABLE:
        fig = px.bar(performance_data, x='Team', y='Revenue',
                     color='Quota_Attainment',
                     title='Team Performance Overview',
                     labels={'Revenue': 'Revenue ($)', 'Quota_Attainment': 'Quota %'})
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.bar_chart(performance_data.set_index('Team')['Revenue'])

def create_interactive_forecast_chart():
    """Create interactive sales forecast chart."""
    forecast_data = pd.DataFrame({
        'Month': ['Oct', 'Nov', 'Dec', 'Jan', 'Feb', 'Mar'],
        'Forecast': [2.4, 2.7, 3.1, 2.8, 3.2, 3.5],
        'Conservative': [2.1, 2.3, 2.6, 2.4, 2.7, 3.0],
        'Aggressive': [2.8, 3.2, 3.7, 3.3, 3.8, 4.2]
    })
    
    if PLOTLY_AVAILABLE:
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(x=forecast_data['Month'], y=forecast_data['Conservative'],
                               mode='lines+markers', name='Conservative',
                               line=dict(color='#ef4444', dash='dash')))
        
        fig.add_trace(go.Scatter(x=forecast_data['Month'], y=forecast_data['Forecast'],
                               mode='lines+markers', name='Forecast',
                               line=dict(color='#3b82f6', width=3)))
        
        fig.add_trace(go.Scatter(x=forecast_data['Month'], y=forecast_data['Aggressive'],
                               mode='lines+markers', name='Aggressive',
                               line=dict(color='#10b981', dash='dot')))
        
        fig.update_layout(
            title='6-Month Sales Forecast',
            xaxis_title='Month',
            yaxis_title='Revenue ($M)',
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.line_chart(forecast_data.set_index('Month'))

def create_b2b_sales_dashboard():
    """Create the main interactive B2B sales dashboard."""
    
    load_b2b_sales_css()
    
    create_b2b_header(
        "B2B Sales Intelligence Dashboard",
        "AI-powered sales analytics, pipeline management, and revenue optimization",
        "🎯"
    )
    
    # Interactive filters and controls
    st.markdown("### 🎛️ Interactive Controls")
    
    col_filter1, col_filter2, col_filter3, col_filter4 = st.columns(4)
    
    with col_filter1:
        time_period = st.selectbox("📅 Time Period", 
            ["Last 7 days", "Last 30 days", "Last 90 days", "This Quarter", "This Year"],
            index=1)
    
    with col_filter2:
        team_filter = st.selectbox("👥 Sales Team", 
            ["All Teams", "Enterprise", "Mid-Market", "SMB", "Inside Sales"])
    
    with col_filter3:
        region_filter = st.selectbox("🌍 Region", 
            ["Global", "North America", "Europe", "Asia-Pacific", "Latin America"])
    
    with col_filter4:
        auto_refresh = st.checkbox("🔄 Auto-refresh", value=True)
        if auto_refresh:
            st.rerun()
    
    # Real-time refresh indicator
    if auto_refresh:
        st.markdown(f"<div style='text-align: right; color: #10b981; font-size: 0.8rem;'>🟢 Live • Last updated: {datetime.now().strftime('%H:%M:%S')}</div>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Dynamic Key Sales Metrics based on filters
    st.subheader("📊 Key Performance Indicators")
    
    # Calculate dynamic metrics based on filters
    metrics = get_dynamic_metrics(time_period, team_filter, region_filter)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        revenue_color = "positive" if metrics['revenue_change'] > 0 else "negative"
        create_sales_metric_card("Monthly Revenue", f"${metrics['revenue']}", 
                               f"{metrics['revenue_change']:+.1f}%", "💰")
    
    with col2:
        pipeline_color = "positive" if metrics['pipeline_change'] > 0 else "negative"
        create_sales_metric_card("Pipeline Value", f"${metrics['pipeline']}", 
                               f"{metrics['pipeline_change']:+.1f}%", "🔄")
    
    with col3:
        conversion_color = "positive" if metrics['conversion_change'] > 0 else "negative"
        create_sales_metric_card("Conversion Rate", f"{metrics['conversion']}%", 
                               f"{metrics['conversion_change']:+.1f}pp", "📈")
    
    with col4:
        deal_size_color = "positive" if metrics['deal_size_change'] > 0 else "negative"
        create_sales_metric_card("Avg Deal Size", f"${metrics['deal_size']}K", 
                               f"{metrics['deal_size_change']:+.1f}%", "💼")
    
    # Interactive Sales Pipeline Overview
    st.subheader("🔄 Interactive Sales Pipeline")
    
    # Pipeline with clickable stages
    pipeline_data = get_pipeline_data(team_filter, region_filter)
    
    col_pipeline1, col_pipeline2 = st.columns([2, 1])
    
    with col_pipeline1:
        if PLOTLY_AVAILABLE:
            create_interactive_pipeline_chart(pipeline_data)
        else:
            create_opportunity_pipeline()
    
    with col_pipeline2:
        st.markdown("**📊 Pipeline Insights:**")
        
        # Interactive pipeline stage details
        selected_stage = st.selectbox("Select Stage for Details:", 
                                    ["Prospect", "Qualified", "Proposal", "Negotiation", "Closed Won"])
        
        stage_details = get_stage_details(selected_stage, pipeline_data)
        
        st.metric("Stage Value", f"${stage_details['value']:.1f}M")
        st.metric("Deals Count", stage_details['count'])
        st.metric("Avg Deal Size", f"${stage_details['avg_size']:.0f}K")
        st.metric("Conversion Rate", f"{stage_details['conversion']:.1f}%")
        
        # Quick action buttons
        st.markdown("**Quick Actions:**")
        if st.button(f"🔍 View {selected_stage} Details", use_container_width=True):
            st.session_state.drill_down_stage = selected_stage
            create_sales_alert(f"Viewing detailed breakdown for {selected_stage} stage", "info")
        
        if st.button("📧 Send Follow-ups", use_container_width=True):
            create_sales_alert(f"Follow-up emails queued for {selected_stage} deals", "success")
    
    # Real-time Activity Feed
    st.markdown("---")
    
    col_activity1, col_activity2 = st.columns([2, 1])
    
    with col_activity1:
        st.subheader("🔥 Real-time Activity Feed")
        
        # Live activity stream
        activity_container = st.container()
        
        with activity_container:
            activities = get_live_activities()
            
            for activity in activities:
                activity_time = activity['time'].strftime("%H:%M")
                
                st.markdown(f"""
                <div style="border-left: 3px solid {activity['color']}; padding: 0.5rem; margin: 0.5rem 0; 
                            background: {activity['bg_color']}; border-radius: 0 8px 8px 0;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <span><strong>{activity['icon']} {activity['title']}</strong></span>
                        <span style="color: #6b7280; font-size: 0.8rem;">{activity_time}</span>
                    </div>
                    <div style="color: #6b7280; margin-top: 0.25rem;">{activity['description']}</div>
                </div>
                """, unsafe_allow_html=True)
        
        if st.button("🔄 Refresh Activity Feed"):
            st.rerun()
    
    with col_activity2:
        st.subheader("⚡ Quick Actions")
        
        # Interactive quick actions with real feedback
        if st.button("➕ Add New Lead", use_container_width=True):
            st.session_state.show_add_lead = True
            create_sales_alert("Opening lead creation form...", "info")
        
        if st.button("📞 Schedule Call", use_container_width=True):
            create_sales_alert("Calendar integration opened", "success")
        
        if st.button("📊 Generate Report", use_container_width=True):
            with st.spinner("Generating report..."):
                time.sleep(2)  # Simulate processing
            create_sales_alert("Sales report generated successfully!", "success")
        
        if st.button("🎯 Update Goals", use_container_width=True):
            st.session_state.show_goals_modal = True
        
        # Show interactive forms based on button clicks
        if st.session_state.get('show_add_lead', False):
            create_interactive_lead_form()
        
        if st.session_state.get('show_goals_modal', False):
            create_goals_update_modal()
    
    # Interactive Charts Section
    st.markdown("---")
    st.subheader("📈 Interactive Analytics")
    
    chart_tab1, chart_tab2, chart_tab3 = st.tabs(["📊 Revenue Trends", "🎯 Performance", "📈 Forecasting"])
    
    with chart_tab1:
        create_interactive_revenue_chart(time_period)
    
    with chart_tab2:
        create_interactive_performance_chart(team_filter)
    
    with chart_tab3:
        create_interactive_forecast_chart()
    
    # Progress towards goals
    st.markdown("---")
    st.subheader("🎯 Goal Progress & Targets")
    
    col1, col2 = st.columns(2)
    
    with col1:
        create_sales_progress_bar("Monthly Revenue Goal", 78.5, "$3.1M")
        create_sales_progress_bar("Quarterly Pipeline", 92.3, "$12M")
        create_sales_progress_bar("New Leads Target", 65.2, "200 leads")
    
    with col2:
        create_sales_progress_bar("Conversion Rate Goal", 89.1, "28%")
        create_sales_progress_bar("Customer Retention", 94.7, "95%")
        create_sales_progress_bar("Meeting Quota", 82.4, "$2.8M")
    
    # Hot Leads and Opportunities
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("🔥 Hot Leads & Opportunities")
        
        # Sample leads data
        leads_data = [
            {"name": "TechCorp Solutions", "contact": "Sarah Johnson", "value": "$125K", "temp": "hot", "stage": "Proposal"},
            {"name": "GlobalTech Industries", "contact": "Mike Chen", "value": "$89K", "temp": "hot", "stage": "Negotiation"},
            {"name": "Innovation Labs", "contact": "Emma Davis", "value": "$67K", "temp": "warm", "stage": "Qualification"},
            {"name": "Future Systems Inc", "contact": "Alex Rodriguez", "value": "$156K", "temp": "hot", "stage": "Demo Scheduled"},
            {"name": "Digital Dynamics", "contact": "Lisa Wang", "value": "$43K", "temp": "warm", "stage": "Discovery"},
        ]
        
        for lead in leads_data:
            col_lead1, col_lead2, col_lead3 = st.columns([2, 1, 1])
            
            with col_lead1:
                create_lead_card(lead["contact"], lead["name"], lead["value"], lead["temp"])
            
            with col_lead2:
                st.markdown(f"**Stage:** {lead['stage']}")
                if st.button(f"📞 Call", key=f"call_{lead['name']}"):
                    create_sales_alert(f"Call scheduled with {lead['contact']}", "success")
            
            with col_lead3:
                st.markdown("**Actions:**")
                if st.button(f"✉️ Email", key=f"email_{lead['name']}"):
                    create_sales_alert(f"Email sent to {lead['contact']}", "info")
    
    with col2:
        st.subheader("📅 Today's Schedule")
        
        # Sample schedule
        schedule = [
            {"time": "09:00", "activity": "Demo with TechCorp", "type": "demo"},
            {"time": "10:30", "activity": "Discovery call - GlobalTech", "type": "call"},
            {"time": "14:00", "activity": "Proposal review", "type": "internal"},
            {"time": "15:30", "activity": "Follow-up: Innovation Labs", "type": "follow-up"},
            {"time": "16:45", "activity": "Team standup", "type": "meeting"}
        ]
        
        for item in schedule:
            activity_icons = {
                "demo": "🖥️",
                "call": "📞",
                "internal": "📋",
                "follow-up": "📧",
                "meeting": "👥"
            }
            
            st.markdown(f"""
            <div class="sales-activity">
                <div class="activity-time">{item['time']}</div>
                <div class="activity-description">
                    {activity_icons.get(item['type'], '📅')} {item['activity']}
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        st.subheader("🎯 Quick Actions")
        
        if st.button("➕ Add New Lead", use_container_width=True):
            st.session_state.show_lead_form = True
        
        if st.button("📊 Generate Report", use_container_width=True):
            create_sales_alert("Sales report generated successfully!", "success")
        
        if st.button("🔄 Sync CRM", use_container_width=True):
            create_sales_alert("CRM sync completed", "info")
    
    # Sales Analytics Charts
    st.subheader("📈 Sales Analytics")
    
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        st.markdown("**Revenue Trend (Last 6 Months)**")
        
        # Sample revenue data
        months = ['May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct']
        revenue = [1.8, 2.1, 2.3, 2.0, 2.2, 2.4]
        
        df_revenue = pd.DataFrame({
            'Month': months,
            'Revenue (M)': revenue
        })
        
        st.line_chart(df_revenue.set_index('Month'))
        
        # Additional metrics
        st.markdown("**📊 Revenue Metrics:**")
        st.markdown("• **Growth Rate:** +18.5% MoM")
        st.markdown("• **Best Month:** October ($2.4M)")
        st.markdown("• **Forecast:** $2.8M (Nov)")
    
    with col_chart2:
        st.markdown("**Lead Source Performance**")
        
        # Sample lead source data
        sources = ['Website', 'Referrals', 'Cold Outreach', 'Events', 'Social Media']
        leads = [35, 28, 20, 12, 5]
        
        df_sources = pd.DataFrame({
            'Source': sources,
            'Leads': leads
        })
        
        st.bar_chart(df_sources.set_index('Source'))
        
        # Lead source metrics
        st.markdown("**🎯 Lead Source Insights:**")
        st.markdown("• **Top Source:** Website (35%)")
        st.markdown("• **Best ROI:** Referrals (28%)")
        st.markdown("• **Growth:** Cold outreach +15%")
    
    # Team Performance
    st.subheader("👥 Sales Team Performance")
    
    team_data = [
        {"name": "John Smith", "quota": 85, "deals": 12, "revenue": "$340K"},
        {"name": "Sarah Johnson", "quota": 92, "deals": 15, "revenue": "$420K"},
        {"name": "Mike Chen", "quota": 78, "deals": 10, "revenue": "$285K"},
        {"name": "Emma Davis", "quota": 105, "deals": 18, "revenue": "$490K"},
    ]
    
    col1, col2, col3, col4 = st.columns(4)
    
    for i, member in enumerate(team_data):
        with [col1, col2, col3, col4][i]:
            st.markdown(f"""
            <div class="sales-metric-card">
                <h3>👤 {member['name']}</h3>
                <div style="font-size: 1.2rem; font-weight: 600; color: #1e3c72; margin: 0.5rem 0;">
                    Quota: {member['quota']}%
                </div>
                <div style="color: #6b7280;">
                    {member['deals']} deals • {member['revenue']}
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Recent Activities Feed
    st.subheader("📋 Recent Sales Activities")
    
    activities = [
        {"time": "10 minutes ago", "activity": "Deal closed with TechCorp Solutions", "value": "$125K", "agent": "Sarah Johnson"},
        {"time": "25 minutes ago", "activity": "Demo completed - Innovation Labs", "value": "$67K", "agent": "Mike Chen"},
        {"time": "1 hour ago", "activity": "Proposal sent to GlobalTech Industries", "value": "$89K", "agent": "John Smith"},
        {"time": "2 hours ago", "activity": "New lead qualified - Future Systems", "value": "$156K", "agent": "Emma Davis"},
        {"time": "3 hours ago", "activity": "Follow-up call scheduled", "value": "$43K", "agent": "Sarah Johnson"},
    ]
    
    for activity in activities:
        st.markdown(f"""
        <div class="sales-activity">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <div class="activity-description">{activity['activity']}</div>
                    <div class="activity-time">👤 {activity['agent']} • {activity['time']}</div>
                </div>
                <div style="font-weight: 700; color: #10b981; font-size: 1.1rem;">
                    {activity['value']}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Lead capture form (if triggered)
    if st.session_state.get('show_lead_form', False):
        with st.expander("📝 Add New Lead", expanded=True):
            with st.form("lead_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    company_name = st.text_input("Company Name")
                    contact_name = st.text_input("Contact Name")
                    email = st.text_input("Email")
                
                with col2:
                    phone = st.text_input("Phone")
                    deal_value = st.text_input("Estimated Deal Value")
                    source = st.selectbox("Lead Source", ["Website", "Referral", "Cold Outreach", "Event", "Social Media"])
                
                notes = st.text_area("Notes")
                
                col_submit1, col_submit2 = st.columns(2)
                
                with col_submit1:
                    if st.form_submit_button("💾 Save Lead", use_container_width=True):
                        create_sales_alert(f"New lead added: {company_name}", "success")
                        st.session_state.show_lead_form = False
                        st.rerun()
                
                with col_submit2:
                    if st.form_submit_button("❌ Cancel", use_container_width=True):
                        st.session_state.show_lead_form = False
                        st.rerun()

if __name__ == "__main__":
    create_b2b_sales_dashboard()