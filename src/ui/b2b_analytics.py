"""
Advanced B2B Sales Analytics and Reporting module.
Comprehensive sales performance analysis, forecasting, and custom reports.
"""

import streamlit as st
import pandas as pd
import sqlite3

# Try to import Plotly, provide fallback if not available
try:
    import plotly.express as px
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False
    px = None
    go = None
    make_subplots = None
from datetime import datetime, timedelta, date
import numpy as np
from typing import Dict, List, Optional, Tuple
from b2b_styles import (
    load_b2b_sales_css, create_b2b_header, create_sales_metric_card,
    create_sales_alert
)

def display_chart(fig, fallback_message="Chart visualization requires Plotly library"):
    """Helper function to display charts with fallback for missing Plotly."""
    if fig and PLOTLY_AVAILABLE:
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info(f"📊 {fallback_message}. Install with: pip install plotly")

# Database connection
DB_PATH = "b2b_crm.db"

def create_sales_analytics_interface():
    """Create the advanced sales analytics interface."""
    
    load_b2b_sales_css()
    
    create_b2b_header("Sales Analytics & Reports", "Comprehensive sales performance analysis and forecasting")
    
    # Main navigation tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Performance Dashboard", "📈 Sales Forecasting", "🎯 Pipeline Analysis", 
        "👥 Team Performance", "📋 Custom Reports"
    ])
    
    with tab1:
        create_performance_dashboard()
    
    with tab2:
        create_sales_forecasting()
    
    with tab3:
        create_pipeline_analysis()
    
    with tab4:
        create_team_performance()
    
    with tab5:
        create_custom_reports()

def create_performance_dashboard():
    """Create the performance dashboard with key metrics and trends."""
    
    st.markdown("### 📊 Sales Performance Overview")
    
    # Date range selector
    col_date1, col_date2, col_date3 = st.columns([1, 1, 2])
    
    with col_date1:
        start_date = st.date_input(
            "Start Date",
            value=date.today() - timedelta(days=90),
            max_value=date.today()
        )
    
    with col_date2:
        end_date = st.date_input(
            "End Date", 
            value=date.today(),
            max_value=date.today()
        )
    
    with col_date3:
        comparison_period = st.selectbox(
            "Compare to Previous:",
            ["Quarter", "Month", "Year", "Same Period Last Year"]
        )
    
    # Get analytics data
    analytics_data = get_sales_analytics_data(start_date, end_date)
    comparison_data = get_comparison_data(start_date, end_date, comparison_period)
    
    # Key Performance Metrics
    st.markdown("---")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        revenue_change = calculate_change(analytics_data['revenue'], comparison_data['revenue'])
        create_sales_metric_card(
            "Total Revenue",
            f"${analytics_data['revenue']:,.0f}",
            f"{revenue_change:+.1f}% vs {comparison_period.lower()}",
            "positive" if revenue_change > 0 else "negative"
        )
    
    with col2:
        deals_change = calculate_change(analytics_data['deals_won'], comparison_data['deals_won'])
        create_sales_metric_card(
            "Deals Won",
            str(analytics_data['deals_won']),
            f"{deals_change:+.1f}% vs {comparison_period.lower()}",
            "positive" if deals_change > 0 else "negative"
        )
    
    with col3:
        conversion_change = calculate_change(analytics_data['conversion_rate'], comparison_data['conversion_rate'])
        create_sales_metric_card(
            "Conversion Rate",
            f"{analytics_data['conversion_rate']:.1f}%",
            f"{conversion_change:+.1f}% vs {comparison_period.lower()}",
            "positive" if conversion_change > 0 else "negative"
        )
    
    with col4:
        cycle_change = calculate_change(analytics_data['avg_cycle_time'], comparison_data['avg_cycle_time'])
        create_sales_metric_card(
            "Avg Sales Cycle",
            f"{analytics_data['avg_cycle_time']:.0f} days",
            f"{cycle_change:+.1f}% vs {comparison_period.lower()}",
            "positive" if cycle_change < 0 else "negative"  # Shorter cycle is better
        )
    
    with col5:
        deal_size_change = calculate_change(analytics_data['avg_deal_size'], comparison_data['avg_deal_size'])
        create_sales_metric_card(
            "Avg Deal Size",
            f"${analytics_data['avg_deal_size']:,.0f}",
            f"{deal_size_change:+.1f}% vs {comparison_period.lower()}",
            "positive" if deal_size_change > 0 else "negative"
        )
    
    # Charts and visualizations
    st.markdown("---")
    
    # Revenue and deals trend
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        st.markdown("#### 📈 Revenue Trend")
        revenue_trend_data = get_revenue_trend(start_date, end_date)
        if revenue_trend_data:
            fig_revenue = create_revenue_trend_chart(revenue_trend_data)
            st.plotly_chart(fig_revenue, use_container_width=True)
        else:
            st.info("No revenue data available for the selected period")
    
    with col_chart2:
        st.markdown("#### 🎯 Conversion Funnel")
        funnel_data = get_conversion_funnel_data(start_date, end_date)
        if funnel_data:
            fig_funnel = create_conversion_funnel_chart(funnel_data)
            st.plotly_chart(fig_funnel, use_container_width=True)
        else:
            st.info("No funnel data available for the selected period")
    
    # Pipeline health and activities
    col_chart3, col_chart4 = st.columns(2)
    
    with col_chart3:
        st.markdown("#### 🔄 Pipeline Health")
        pipeline_health = get_pipeline_health_data()
        if pipeline_health:
            fig_pipeline = create_pipeline_health_chart(pipeline_health)
            st.plotly_chart(fig_pipeline, use_container_width=True)
        else:
            st.info("No pipeline data available")
    
    with col_chart4:
        st.markdown("#### 📅 Activity Heatmap")
        activity_data = get_activity_heatmap_data(start_date, end_date)
        if activity_data:
            fig_heatmap = create_activity_heatmap(activity_data)
            st.plotly_chart(fig_heatmap, use_container_width=True)
        else:
            st.info("No activity data available")

def create_sales_forecasting():
    """Create the sales forecasting interface."""
    
    st.markdown("### 📈 Sales Forecasting")
    
    # Forecasting parameters
    col_forecast1, col_forecast2, col_forecast3 = st.columns(3)
    
    with col_forecast1:
        forecast_period = st.selectbox(
            "Forecast Period:",
            ["Next Quarter", "Next 6 Months", "Next Year", "Custom"]
        )
    
    with col_forecast2:
        forecast_method = st.selectbox(
            "Forecasting Method:",
            ["Pipeline Based", "Historical Trend", "Weighted Pipeline", "Conservative"]
        )
    
    with col_forecast3:
        confidence_level = st.slider("Confidence Level (%)", 50, 95, 85)
    
    # Generate forecast
    if st.button("🚀 Generate Forecast", use_container_width=True):
        forecast_data = generate_sales_forecast(forecast_period, forecast_method, confidence_level)
        
        if forecast_data:
            # Display forecast summary
            st.markdown("---")
            st.markdown("#### 🎯 Forecast Summary")
            
            col_summary1, col_summary2, col_summary3, col_summary4 = st.columns(4)
            
            with col_summary1:
                create_sales_metric_card(
                    "Predicted Revenue",
                    f"${forecast_data['predicted_revenue']:,.0f}",
                    f"Range: ${forecast_data['min_revenue']:,.0f} - ${forecast_data['max_revenue']:,.0f}",
                    "positive"
                )
            
            with col_summary2:
                create_sales_metric_card(
                    "Expected Deals",
                    str(forecast_data['predicted_deals']),
                    f"Range: {forecast_data['min_deals']} - {forecast_data['max_deals']}",
                    "positive"
                )
            
            with col_summary3:
                create_sales_metric_card(
                    "Forecast Accuracy",
                    f"{forecast_data['accuracy']:.1f}%",
                    f"Based on historical data",
                    "positive"
                )
            
            with col_summary4:
                create_sales_metric_card(
                    "Confidence Score",
                    f"{confidence_level}%",
                    f"Method: {forecast_method}",
                    "positive"
                )
            
            # Forecast chart
            st.markdown("#### 📊 Revenue Forecast Chart")
            fig_forecast = create_forecast_chart(forecast_data)
            st.plotly_chart(fig_forecast, use_container_width=True)
            
            # Key assumptions and risks
            col_assumptions, col_risks = st.columns(2)
            
            with col_assumptions:
                st.markdown("#### ✅ Key Assumptions")
                st.markdown("• Current pipeline conversion rates will maintain")
                st.markdown("• Average deal size remains consistent")
                st.markdown("• Sales cycle times stay within normal range")
                st.markdown("• No major market disruptions")
                st.markdown("• Team capacity remains stable")
            
            with col_risks:
                st.markdown("#### ⚠️ Risk Factors")
                st.markdown("• Economic conditions may impact deal closures")
                st.markdown("• Competitive pressure could affect pricing")
                st.markdown("• Seasonal variations in buying patterns")
                st.markdown("• Team turnover could impact performance")
                st.markdown("• Product/market changes may shift demand")

def create_pipeline_analysis():
    """Create the pipeline analysis interface."""
    
    st.markdown("### 🎯 Pipeline Analysis")
    
    # Pipeline health overview
    pipeline_data = get_detailed_pipeline_data()
    
    if pipeline_data:
        # Pipeline value by stage
        st.markdown("#### 💰 Pipeline Value by Stage")
        
        col_pipe1, col_pipe2 = st.columns([2, 1])
        
        with col_pipe1:
            fig_pipeline_value = create_pipeline_value_chart(pipeline_data)
            if fig_pipeline_value and PLOTLY_AVAILABLE:
                st.plotly_chart(fig_pipeline_value, use_container_width=True)
            else:
                st.info("📊 Chart visualization requires Plotly library. Install with: pip install plotly")
        
        with col_pipe2:
            st.markdown("**Pipeline Health Score**")
            
            health_score = calculate_pipeline_health_score(pipeline_data)
            
            if health_score >= 80:
                st.success(f"🟢 Excellent: {health_score:.0f}/100")
            elif health_score >= 60:
                st.warning(f"🟡 Good: {health_score:.0f}/100") 
            else:
                st.error(f"🔴 Needs Attention: {health_score:.0f}/100")
            
            st.markdown("**Key Metrics:**")
            st.markdown(f"• Pipeline Coverage: {pipeline_data['coverage']:.1f}x")
            st.markdown(f"• Avg Deal Age: {pipeline_data['avg_age']:.0f} days")
            st.markdown(f"• Velocity: ${pipeline_data['velocity']:,.0f}/day")
        
        # Deal progression analysis
        st.markdown("---")
        st.markdown("#### ⏱️ Deal Progression Analysis")
        
        progression_data = get_deal_progression_data()
        
        if progression_data:
            col_prog1, col_prog2 = st.columns(2)
            
            with col_prog1:
                st.markdown("**Stage Conversion Rates**")
                fig_conversion = create_stage_conversion_chart(progression_data)
                st.plotly_chart(fig_conversion, use_container_width=True)
            
            with col_prog2:
                st.markdown("**Average Time in Each Stage**")
                fig_stage_time = create_stage_time_chart(progression_data)
                st.plotly_chart(fig_stage_time, use_container_width=True)
        
        # Pipeline bottlenecks
        st.markdown("---")
        st.markdown("#### 🚧 Pipeline Bottlenecks")
        
        bottlenecks = identify_pipeline_bottlenecks(progression_data)
        
        for bottleneck in bottlenecks:
            if bottleneck['severity'] == 'high':
                st.error(f"🔴 **{bottleneck['stage']}**: {bottleneck['issue']} - {bottleneck['recommendation']}")
            elif bottleneck['severity'] == 'medium':
                st.warning(f"🟡 **{bottleneck['stage']}**: {bottleneck['issue']} - {bottleneck['recommendation']}")
            else:
                st.info(f"🟢 **{bottleneck['stage']}**: {bottleneck['issue']} - {bottleneck['recommendation']}")

def create_team_performance():
    """Create the team performance analysis interface."""
    
    st.markdown("### 👥 Sales Team Performance")
    
    # Team overview metrics
    team_data = get_team_performance_data()
    
    if team_data:
        # Individual performance leaderboard
        st.markdown("#### 🏆 Performance Leaderboard")
        
        df_team = pd.DataFrame(team_data)
        df_team = df_team.sort_values('revenue', ascending=False)
        
        # Top performers
        col_leader1, col_leader2, col_leader3 = st.columns(3)
        
        with col_leader1:
            top_performer = df_team.iloc[0]
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #FFD700, #FFA500); padding: 20px; border-radius: 15px; text-align: center; color: white;">
                <h3>🥇 #{1}</h3>
                <h4>{top_performer['name']}</h4>
                <p><strong>${top_performer['revenue']:,.0f}</strong> Revenue</p>
                <p>{top_performer['deals']} Deals | {top_performer['conversion_rate']:.1f}% Conv.</p>
            </div>
            """, unsafe_allow_html=True)
        
        if len(df_team) > 1:
            with col_leader2:
                second_performer = df_team.iloc[1]
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #C0C0C0, #A9A9A9); padding: 20px; border-radius: 15px; text-align: center; color: white;">
                    <h3>🥈 #{2}</h3>
                    <h4>{second_performer['name']}</h4>
                    <p><strong>${second_performer['revenue']:,.0f}</strong> Revenue</p>
                    <p>{second_performer['deals']} Deals | {second_performer['conversion_rate']:.1f}% Conv.</p>
                </div>
                """, unsafe_allow_html=True)
        
        if len(df_team) > 2:
            with col_leader3:
                third_performer = df_team.iloc[2]
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #CD7F32, #B8860B); padding: 20px; border-radius: 15px; text-align: center; color: white;">
                    <h3>🥉 #{3}</h3>
                    <h4>{third_performer['name']}</h4>
                    <p><strong>${third_performer['revenue']:,.0f}</strong> Revenue</p>
                    <p>{third_performer['deals']} Deals | {third_performer['conversion_rate']:.1f}% Conv.</p>
                </div>
                """, unsafe_allow_html=True)
        
        # Detailed team table
        st.markdown("---")
        st.markdown("#### 📊 Detailed Team Performance")
        
        # Create interactive table
        df_display = df_team.copy()
        df_display['Revenue'] = df_display['revenue'].apply(lambda x: f"${x:,.0f}")
        df_display['Conversion Rate'] = df_display['conversion_rate'].apply(lambda x: f"{x:.1f}%")
        df_display['Avg Deal Size'] = df_display['avg_deal_size'].apply(lambda x: f"${x:,.0f}")
        
        st.dataframe(
            df_display[['name', 'Revenue', 'deals', 'Conversion Rate', 'Avg Deal Size', 'activities']].rename(columns={
                'name': 'Sales Rep',
                'deals': 'Deals Won',
                'activities': 'Activities'
            }),
            use_container_width=True
        )
        
        # Performance trends
        st.markdown("---")
        st.markdown("#### 📈 Performance Trends")
        
        selected_rep = st.selectbox("Select Sales Rep:", df_team['name'].tolist())
        
        if selected_rep:
            rep_trend_data = get_rep_performance_trend(selected_rep)
            
            if rep_trend_data:
                fig_rep_trend = create_rep_performance_chart(rep_trend_data, selected_rep)
                st.plotly_chart(fig_rep_trend, use_container_width=True)
            else:
                st.info(f"No trend data available for {selected_rep}")

def create_custom_reports():
    """Create the custom reports interface."""
    
    st.markdown("### 📋 Custom Reports")
    
    # Report builder
    st.markdown("#### 🛠️ Report Builder")
    
    col_report1, col_report2 = st.columns(2)
    
    with col_report1:
        report_type = st.selectbox(
            "Report Type:",
            ["Revenue Analysis", "Pipeline Report", "Activity Summary", "Conversion Analysis", "Custom Query"]
        )
        
        date_range = st.selectbox(
            "Date Range:",
            ["Last 7 days", "Last 30 days", "Last Quarter", "Last Year", "Custom Range"]
        )
        
        if date_range == "Custom Range":
            custom_start = st.date_input("Start Date")
            custom_end = st.date_input("End Date")
    
    with col_report2:
        groupby_options = st.multiselect(
            "Group By:",
            ["Date", "Sales Rep", "Industry", "Deal Size", "Lead Source", "Stage"]
        )
        
        filters = st.multiselect(
            "Filters:",
            ["Won Deals Only", "Lost Deals Only", "Active Pipeline", "Specific Rep", "Industry Filter"]
        )
        
        export_format = st.selectbox(
            "Export Format:",
            ["View in App", "Download CSV", "Download PDF", "Email Report"]
        )
    
    # Generate report
    if st.button("📊 Generate Report", use_container_width=True):
        
        if report_type == "Revenue Analysis":
            generate_revenue_analysis_report(date_range, groupby_options, filters)
        
        elif report_type == "Pipeline Report":
            generate_pipeline_report(date_range, groupby_options, filters)
        
        elif report_type == "Activity Summary":
            generate_activity_summary_report(date_range, groupby_options, filters)
        
        elif report_type == "Conversion Analysis":
            generate_conversion_analysis_report(date_range, groupby_options, filters)
        
        else:
            st.info("Custom query builder coming soon!")
    
    # Pre-built reports
    st.markdown("---")
    st.markdown("#### 📋 Pre-built Reports")
    
    col_prebuilt1, col_prebuilt2, col_prebuilt3 = st.columns(3)
    
    with col_prebuilt1:
        if st.button("📊 Monthly Sales Summary", use_container_width=True):
            generate_monthly_sales_summary()
    
    with col_prebuilt2:
        if st.button("🎯 Pipeline Health Check", use_container_width=True):
            generate_pipeline_health_report()
    
    with col_prebuilt3:
        if st.button("👥 Team Performance Review", use_container_width=True):
            generate_team_performance_report()

# Helper functions for data analysis

def get_sales_analytics_data(start_date: date, end_date: date) -> Dict:
    """Get sales analytics data for the specified period."""
    # Simulate analytics data - in a real app this would query the database
    return {
        'revenue': 2400000,
        'deals_won': 48,
        'conversion_rate': 24.8,
        'avg_cycle_time': 45,
        'avg_deal_size': 50000
    }

def get_comparison_data(start_date: date, end_date: date, comparison_period: str) -> Dict:
    """Get comparison data for the previous period."""
    # Simulate comparison data
    return {
        'revenue': 2100000,
        'deals_won': 42,
        'conversion_rate': 22.1,
        'avg_cycle_time': 52,
        'avg_deal_size': 48000
    }

def calculate_change(current: float, previous: float) -> float:
    """Calculate percentage change between current and previous values."""
    if previous == 0:
        return 0
    return ((current - previous) / previous) * 100

def get_revenue_trend(start_date: date, end_date: date) -> List[Dict]:
    """Get revenue trend data for charting."""
    # Simulate trend data
    dates = pd.date_range(start_date, end_date, freq='W')
    return [
        {'date': d.strftime('%Y-%m-%d'), 'revenue': np.random.randint(50000, 150000)}
        for d in dates
    ]

def create_pipeline_value_chart(data: List[Dict]):
    """Create pipeline value chart."""
    if not PLOTLY_AVAILABLE:
        return None
    
    df = pd.DataFrame(data)
    
    fig = px.bar(
        df,
        x='stage',
        y='value', 
        title='Pipeline Value by Stage',
        color='stage',
        color_discrete_sequence=['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe']
    )
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='#333',
        height=400,
        showlegend=False
    )
    
    return fig

def create_revenue_trend_chart(data: List[Dict]):
    """Create revenue trend chart."""
    if not PLOTLY_AVAILABLE:
        return None
        
    df = pd.DataFrame(data)
    fig = px.line(
        df, x='date', y='revenue',
        title="Weekly Revenue Trend",
        labels={'revenue': 'Revenue ($)', 'date': 'Date'}
    )
    fig.update_layout(height=350)
    return fig

def get_conversion_funnel_data(start_date: date, end_date: date) -> List[Dict]:
    """Get conversion funnel data."""
    return [
        {'stage': 'Leads', 'count': 1000},
        {'stage': 'Qualified', 'count': 400},
        {'stage': 'Proposal', 'count': 150},
        {'stage': 'Negotiation', 'count': 80},
        {'stage': 'Won', 'count': 48}
    ]

def create_conversion_funnel_chart(data: List[Dict]):
    """Create conversion funnel chart."""
    if not PLOTLY_AVAILABLE:
        return None
        
    fig = go.Figure()
    
    fig.add_trace(go.Funnel(
        y = [d['stage'] for d in data],
        x = [d['count'] for d in data],
        textinfo = "value+percent initial"
    ))
    
    fig.update_layout(height=350, title="Conversion Funnel")
    return fig

def get_pipeline_health_data() -> List[Dict]:
    """Get pipeline health data."""
    return [
        {'stage': 'Prospecting', 'value': 500000, 'count': 25},
        {'stage': 'Qualification', 'value': 750000, 'count': 20},
        {'stage': 'Proposal', 'value': 600000, 'count': 12},
        {'stage': 'Negotiation', 'value': 400000, 'count': 8}
    ]

def create_pipeline_health_chart(data: List[Dict]):
    """Create pipeline health chart."""
    if not PLOTLY_AVAILABLE:
        return None
        
    df = pd.DataFrame(data)
    
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Pipeline Value by Stage', 'Deal Count by Stage'),
        specs=[[{"type": "bar"}, {"type": "bar"}]]
    )
    
    fig.add_trace(
        go.Bar(x=df['stage'], y=df['value'], name='Value ($)'),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Bar(x=df['stage'], y=df['count'], name='Count'),
        row=1, col=2
    )
    
    fig.update_layout(height=350, showlegend=False)
    return fig

def get_activity_heatmap_data(start_date: date, end_date: date) -> List[Dict]:
    """Get activity heatmap data."""
    # Simulate activity data
    dates = pd.date_range(start_date, end_date, freq='D')
    return [
        {
            'date': d.strftime('%Y-%m-%d'),
            'day_of_week': d.strftime('%A'),
            'activities': np.random.randint(0, 20)
        }
        for d in dates
    ]

def create_activity_heatmap(data: List[Dict]):
    """Create activity heatmap."""
    df = pd.DataFrame(data)
    
    # Group by day of week
    heatmap_data = df.groupby('day_of_week')['activities'].sum().reindex([
        'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'
    ])
    
    fig = go.Figure(data=go.Heatmap(
        z=[heatmap_data.values],
        x=heatmap_data.index,
        y=['Activities'],
        colorscale='Blues'
    ))
    
    fig.update_layout(height=150, title="Activity Heatmap by Day")
    return fig

def generate_sales_forecast(forecast_period: str, method: str, confidence: int) -> Dict:
    """Generate sales forecast based on parameters."""
    # Simulate forecast generation
    base_revenue = 800000  # Base monthly revenue
    
    if forecast_period == "Next Quarter":
        months = 3
    elif forecast_period == "Next 6 Months":
        months = 6
    else:
        months = 12
    
    # Apply method adjustments
    if method == "Conservative":
        multiplier = 0.8
    elif method == "Weighted Pipeline":
        multiplier = 1.1
    else:
        multiplier = 1.0
    
    predicted_revenue = base_revenue * months * multiplier
    variance = predicted_revenue * 0.2  # 20% variance
    
    return {
        'predicted_revenue': predicted_revenue,
        'min_revenue': predicted_revenue - variance,
        'max_revenue': predicted_revenue + variance,
        'predicted_deals': int(predicted_revenue / 50000),
        'min_deals': int((predicted_revenue - variance) / 50000),
        'max_deals': int((predicted_revenue + variance) / 50000),
        'accuracy': 85.5,
        'period_months': months
    }

def create_forecast_chart(forecast_data: Dict):
    """Create forecast visualization chart."""
    if not PLOTLY_AVAILABLE:
        return None
        
    months = forecast_data['period_months']
    monthly_revenue = forecast_data['predicted_revenue'] / months
    
    # Create monthly projections
    dates = pd.date_range(start=datetime.now(), periods=months, freq='M')
    projections = []
    
    for i, date in enumerate(dates):
        projections.append({
            'month': date.strftime('%Y-%m'),
            'revenue': monthly_revenue * (1 + np.random.normal(0, 0.1))  # Add some variation
        })
    
    df = pd.DataFrame(projections)
    
    fig = px.line(
        df, x='month', y='revenue',
        title="Revenue Forecast by Month",
        labels={'revenue': 'Revenue ($)', 'month': 'Month'}
    )
    
    # Add confidence interval
    upper_bound = df['revenue'] * 1.2
    lower_bound = df['revenue'] * 0.8
    
    fig.add_trace(go.Scatter(
        x=df['month'], y=upper_bound,
        fill=None, mode='lines', line_color='rgba(0,0,0,0)', showlegend=False
    ))
    
    fig.add_trace(go.Scatter(
        x=df['month'], y=lower_bound,
        fill='tonexty', mode='lines', line_color='rgba(0,0,0,0)',
        name='Confidence Interval', fillcolor='rgba(68, 68, 68, 0.3)'
    ))
    
    fig.update_layout(height=400)
    return fig

def get_detailed_pipeline_data() -> Dict:
    """Get detailed pipeline analysis data."""
    return {
        'coverage': 3.2,  # Pipeline coverage ratio
        'avg_age': 34,    # Average deal age in days
        'velocity': 15000, # Daily pipeline velocity
        'total_value': 2500000
    }

def calculate_pipeline_health_score(pipeline_data: Dict) -> float:
    """Calculate pipeline health score (0-100)."""
    # Simple scoring algorithm
    coverage_score = min(pipeline_data['coverage'] / 3.0 * 40, 40)  # Max 40 points
    age_score = max(40 - (pipeline_data['avg_age'] - 30), 0)        # Max 30 points  
    velocity_score = min(pipeline_data['velocity'] / 10000 * 30, 30) # Max 30 points
    
    return coverage_score + age_score + velocity_score

def get_deal_progression_data() -> List[Dict]:
    """Get deal progression analysis data."""
    return [
        {'stage': 'Prospecting', 'conversion_rate': 40, 'avg_days': 7},
        {'stage': 'Qualification', 'conversion_rate': 75, 'avg_days': 14},
        {'stage': 'Proposal', 'conversion_rate': 60, 'avg_days': 21},
        {'stage': 'Negotiation', 'conversion_rate': 80, 'avg_days': 10}
    ]

def create_stage_conversion_chart(data: List[Dict]):
    """Create stage conversion chart."""
    if not PLOTLY_AVAILABLE:
        return None
        
    df = pd.DataFrame(data)
    fig = px.bar(
        df, x='stage', y='conversion_rate',
        title="Stage Conversion Rates (%)",
        labels={'conversion_rate': 'Conversion Rate (%)', 'stage': 'Sales Stage'}
    )
    fig.update_layout(height=300)
    return fig

def create_stage_time_chart(data: List[Dict]):
    """Create average time in stage chart."""
    if not PLOTLY_AVAILABLE:
        return None
    df = pd.DataFrame(data)
    fig = px.bar(
        df, x='stage', y='avg_days',
        title="Average Days in Each Stage",
        labels={'avg_days': 'Days', 'stage': 'Sales Stage'}
    )
    fig.update_layout(height=300)
    return fig

def identify_pipeline_bottlenecks(progression_data: List[Dict]) -> List[Dict]:
    """Identify pipeline bottlenecks and recommendations."""
    bottlenecks = []
    
    for stage_data in progression_data:
        if stage_data['conversion_rate'] < 50:
            bottlenecks.append({
                'stage': stage_data['stage'],
                'issue': f"Low conversion rate ({stage_data['conversion_rate']}%)",
                'recommendation': "Review qualification criteria and sales process",
                'severity': 'high'
            })
        elif stage_data['avg_days'] > 20:
            bottlenecks.append({
                'stage': stage_data['stage'], 
                'issue': f"Long cycle time ({stage_data['avg_days']} days)",
                'recommendation': "Streamline decision-making process",
                'severity': 'medium'
            })
        else:
            bottlenecks.append({
                'stage': stage_data['stage'],
                'issue': "No major issues identified",
                'recommendation': "Continue monitoring performance",
                'severity': 'low'
            })
    
    return bottlenecks

def get_team_performance_data() -> List[Dict]:
    """Get team performance data."""
    return [
        {'name': 'Sarah Johnson', 'revenue': 420000, 'deals': 12, 'conversion_rate': 28.5, 'avg_deal_size': 35000, 'activities': 145},
        {'name': 'Mike Chen', 'revenue': 380000, 'deals': 10, 'conversion_rate': 25.2, 'avg_deal_size': 38000, 'activities': 132},
        {'name': 'Emily Rodriguez', 'revenue': 350000, 'deals': 14, 'conversion_rate': 31.1, 'avg_deal_size': 25000, 'activities': 168},
        {'name': 'David Kim', 'revenue': 320000, 'deals': 8, 'conversion_rate': 22.8, 'avg_deal_size': 40000, 'activities': 118},
        {'name': 'Lisa Thompson', 'revenue': 290000, 'deals': 11, 'conversion_rate': 26.9, 'avg_deal_size': 26000, 'activities': 156}
    ]

def get_rep_performance_trend(rep_name: str) -> List[Dict]:
    """Get performance trend for a specific rep."""
    # Simulate trend data
    dates = pd.date_range(start=datetime.now() - timedelta(days=90), periods=13, freq='W')
    return [
        {
            'week': d.strftime('%Y-%m-%d'),
            'revenue': np.random.randint(20000, 50000),
            'deals': np.random.randint(1, 4),
            'activities': np.random.randint(8, 25)
        }
        for d in dates
    ]

def create_rep_performance_chart(trend_data: List[Dict], rep_name: str):
    """Create rep performance trend chart."""
    if not PLOTLY_AVAILABLE:
        return None
        
    df = pd.DataFrame(trend_data)
    
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=(f'{rep_name} - Revenue Trend', f'{rep_name} - Activity Trend'),
        vertical_spacing=0.15
    )
    
    fig.add_trace(
        go.Scatter(x=df['week'], y=df['revenue'], mode='lines+markers', name='Revenue'),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Scatter(x=df['week'], y=df['activities'], mode='lines+markers', name='Activities'),
        row=2, col=1
    )
    
    fig.update_layout(height=500, showlegend=False)
    return fig

# Report generation functions

def generate_revenue_analysis_report(date_range: str, groupby: List[str], filters: List[str]):
    """Generate revenue analysis report."""
    st.markdown("### 📊 Revenue Analysis Report")
    
    # Simulate report data
    st.markdown("#### Key Findings")
    st.markdown("• Total revenue increased 15.2% compared to previous period")
    st.markdown("• Enterprise deals contributed 65% of total revenue")
    st.markdown("• Q4 shows strong momentum with 23% month-over-month growth")
    
    # Mock chart
    revenue_data = pd.DataFrame({
        'Month': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
        'Revenue': [180000, 220000, 195000, 245000, 280000, 315000]
    })
    
    fig = px.bar(revenue_data, x='Month', y='Revenue', title="Monthly Revenue Breakdown")
    st.plotly_chart(fig, use_container_width=True)

def generate_pipeline_report(date_range: str, groupby: List[str], filters: List[str]):
    """Generate pipeline report."""
    st.markdown("### 🎯 Pipeline Analysis Report")
    
    st.markdown("#### Pipeline Summary")
    st.markdown("• Total pipeline value: $2.5M")
    st.markdown("• 67 active opportunities")
    st.markdown("• Average deal size: $37,500")
    st.markdown("• Pipeline coverage ratio: 3.2x")
    
    create_sales_alert("Pipeline is healthy with good coverage ratio!", "success")

def generate_activity_summary_report(date_range: str, groupby: List[str], filters: List[str]):
    """Generate activity summary report.""" 
    st.markdown("### 📅 Activity Summary Report")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        create_sales_metric_card("Total Calls", "342", "+12% vs last month", "positive")
    
    with col2:
        create_sales_metric_card("Emails Sent", "1,256", "+8% vs last month", "positive")
    
    with col3:
        create_sales_metric_card("Meetings", "89", "+15% vs last month", "positive")

def generate_conversion_analysis_report(date_range: str, groupby: List[str], filters: List[str]):
    """Generate conversion analysis report."""
    st.markdown("### 🎯 Conversion Analysis Report")
    
    st.markdown("#### Conversion Funnel Performance") 
    st.markdown("• Lead to Qualified: 40%")
    st.markdown("• Qualified to Proposal: 75%")
    st.markdown("• Proposal to Closed-Won: 60%")
    st.markdown("• Overall conversion rate: 18%")

def generate_monthly_sales_summary():
    """Generate monthly sales summary.""" 
    st.markdown("### 📊 Monthly Sales Summary - October 2025")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        create_sales_metric_card("Revenue", "$425,000", "+18% MoM", "positive")
    
    with col2:
        create_sales_metric_card("New Deals", "15", "+3 vs last month", "positive")
    
    with col3:
        create_sales_metric_card("Conversion", "24.5%", "+1.2% MoM", "positive")
    
    with col4:
        create_sales_metric_card("Pipeline", "$2.1M", "+15% MoM", "positive")

def generate_pipeline_health_report():
    """Generate pipeline health report."""
    st.markdown("### 🎯 Pipeline Health Check")
    
    st.success("✅ **Overall Pipeline Health: GOOD**")
    
    st.markdown("#### Health Indicators")
    st.markdown("✅ Pipeline coverage ratio is healthy (3.2x)")
    st.markdown("✅ Average deal age is within normal range (34 days)")
    st.markdown("⚠️ Negotiation stage has lower conversion rate (need improvement)")
    st.markdown("✅ New lead generation is on track")

def generate_team_performance_report():
    """Generate team performance report."""
    st.markdown("### 👥 Team Performance Review")
    
    st.markdown("#### Team Highlights")
    st.markdown("🏆 **Top Performer:** Sarah Johnson - $420K revenue")
    st.markdown("📈 **Biggest Improver:** Emily Rodriguez - +35% conversion rate")
    st.markdown("⚡ **Most Active:** Emily Rodriguez - 168 activities")
    
    st.markdown("#### Areas for Development")
    st.markdown("• Provide additional negotiation training")
    st.markdown("• Increase activity levels for underperforming reps")
    st.markdown("• Share best practices from top performers")

if __name__ == "__main__":
    create_sales_analytics_interface()