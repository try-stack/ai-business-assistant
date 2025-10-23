"""
B2B Sales Reporting and Analytics Dashboard.
Comprehensive reporting system for sales performance, automation metrics, and business intelligence.
"""

import streamlit as st
import sqlite3
import pandas as pd
import json
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional, Tuple, Any
# Plotly imports - will be enabled once environment is properly configured
try:
    import plotly.express as px
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False
    # Fallback for when plotly is not available
    class MockPlotly:
        def line(self, *args, **kwargs): return None
        def bar(self, *args, **kwargs): return None
        def pie(self, *args, **kwargs): return None
    px = MockPlotly()
    go = MockPlotly()
    make_subplots = lambda *args, **kwargs: None
from b2b_styles import (
    load_b2b_sales_css, create_b2b_header, create_sales_metric_card,
    create_sales_alert
)

# Database setup
DB_PATH = "b2b_crm.db"

def init_reporting_database():
    """Initialize reporting and analytics database tables."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Sales reports table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS sales_reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        report_name TEXT NOT NULL,
        report_type TEXT NOT NULL,
        parameters TEXT,
        schedule TEXT,
        recipients TEXT,
        last_generated TIMESTAMP,
        is_active BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Report schedules table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS report_schedules (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        report_id INTEGER,
        frequency TEXT NOT NULL,
        day_of_week INTEGER,
        day_of_month INTEGER,
        time_of_day TEXT,
        next_run TIMESTAMP,
        is_active BOOLEAN DEFAULT 1,
        FOREIGN KEY (report_id) REFERENCES sales_reports (id)
    )
    ''')
    
    # Analytics dashboards table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS analytics_dashboards (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT,
        widgets TEXT,
        layout TEXT,
        permissions TEXT,
        is_public BOOLEAN DEFAULT 0,
        created_by TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # KPI definitions table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS kpi_definitions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT,
        calculation_type TEXT,
        formula TEXT,
        target_value REAL,
        unit TEXT,
        category TEXT,
        is_active BOOLEAN DEFAULT 1
    )
    ''')
    
    # KPI values table (historical tracking)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS kpi_values (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kpi_id INTEGER,
        value REAL,
        period_start DATE,
        period_end DATE,
        calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (kpi_id) REFERENCES kpi_definitions (id)
    )
    ''')
    
    conn.commit()
    conn.close()
    
    # Insert default KPIs
    insert_default_kpis()

def insert_default_kpis():
    """Insert default KPI definitions."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    default_kpis = [
        {
            "name": "Monthly Recurring Revenue (MRR)",
            "description": "Total monthly recurring revenue from subscriptions",
            "calculation_type": "sum",
            "formula": "SUM(subscription_value WHERE status='active')",
            "target_value": 50000.0,
            "unit": "USD",
            "category": "Revenue"
        },
        {
            "name": "Customer Acquisition Cost (CAC)",
            "description": "Average cost to acquire a new customer",
            "calculation_type": "ratio",
            "formula": "marketing_spend / new_customers",
            "target_value": 500.0,
            "unit": "USD",
            "category": "Marketing"
        },
        {
            "name": "Lead Conversion Rate",
            "description": "Percentage of leads that convert to customers",
            "calculation_type": "percentage",
            "formula": "(converted_leads / total_leads) * 100",
            "target_value": 15.0,
            "unit": "%",
            "category": "Sales"
        },
        {
            "name": "Average Deal Size",
            "description": "Average value of closed deals",
            "calculation_type": "average",
            "formula": "AVG(deal_value WHERE status='closed_won')",
            "target_value": 5000.0,
            "unit": "USD",
            "category": "Sales"
        },
        {
            "name": "Sales Cycle Length",
            "description": "Average time from lead to close",
            "calculation_type": "average",
            "formula": "AVG(close_date - created_date WHERE status='closed_won')",
            "target_value": 30.0,
            "unit": "days",
            "category": "Sales"
        },
        {
            "name": "Customer Lifetime Value (CLV)",
            "description": "Predicted revenue from customer relationship",
            "calculation_type": "calculated",
            "formula": "avg_order_value * purchase_frequency * customer_lifespan",
            "target_value": 10000.0,
            "unit": "USD",
            "category": "Revenue"
        },
        {
            "name": "Churn Rate",
            "description": "Percentage of customers lost per month",
            "calculation_type": "percentage",
            "formula": "(churned_customers / total_customers) * 100",
            "target_value": 5.0,
            "unit": "%",
            "category": "Retention"
        },
        {
            "name": "Pipeline Velocity",
            "description": "Rate at which deals move through pipeline",
            "calculation_type": "calculated",
            "formula": "(deals_in_pipeline * win_rate * avg_deal_size) / avg_sales_cycle",
            "target_value": 15000.0,
            "unit": "USD/day",
            "category": "Sales"
        }
    ]
    
    for kpi in default_kpis:
        cursor.execute("""
            INSERT OR IGNORE INTO kpi_definitions 
            (name, description, calculation_type, formula, target_value, unit, category)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            kpi["name"], kpi["description"], kpi["calculation_type"],
            kpi["formula"], kpi["target_value"], kpi["unit"], kpi["category"]
        ))
    
    conn.commit()
    conn.close()

def create_reporting_dashboard():
    """Create the main reporting and analytics dashboard."""
    
    load_b2b_sales_css()
    init_reporting_database()
    
    create_b2b_header("Sales Analytics & Reporting", "Comprehensive business intelligence and automated reporting")
    
    # Main navigation tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Executive Dashboard", "📈 Sales Analytics", "🤖 Automation Reports", "📋 Custom Reports", "⚙️ Report Builder"
    ])
    
    with tab1:
        create_executive_dashboard_tab()
    
    with tab2:
        create_sales_analytics_tab()
    
    with tab3:
        create_automation_reports_tab()
    
    with tab4:
        create_custom_reports_tab()
    
    with tab5:
        create_report_builder_tab()

def create_executive_dashboard_tab():
    """Create the executive dashboard with key metrics."""
    
    st.markdown("### 📊 Executive Dashboard")
    
    # Time period selector
    col_period1, col_period2, col_period3 = st.columns([2, 2, 1])
    
    with col_period1:
        date_range = st.date_input(
            "Date Range",
            value=(date.today() - timedelta(days=30), date.today()),
            key="exec_date_range"
        )
    
    with col_period2:
        comparison_period = st.selectbox(
            "Compare to",
            ["Previous period", "Same period last year", "No comparison"],
            key="exec_comparison"
        )
    
    with col_period3:
        if st.button("🔄 Refresh", use_container_width=True):
            st.rerun()
    
    # Key performance metrics
    st.markdown("---")
    
    # Get executive metrics
    exec_metrics = get_executive_metrics(date_range)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        create_sales_metric_card(
            "Total Revenue",
            f"${exec_metrics['total_revenue']:,.0f}",
            f"{exec_metrics['revenue_change']:+.1f}% vs last period",
            "positive" if exec_metrics['revenue_change'] > 0 else "negative"
        )
    
    with col2:
        create_sales_metric_card(
            "New Customers",
            str(exec_metrics['new_customers']),
            f"{exec_metrics['customers_change']:+.1f}% vs last period",
            "positive" if exec_metrics['customers_change'] > 0 else "negative"
        )
    
    with col3:
        create_sales_metric_card(
            "Conversion Rate",
            f"{exec_metrics['conversion_rate']:.1f}%",
            f"{exec_metrics['conversion_change']:+.1f}pp vs last period",
            "positive" if exec_metrics['conversion_change'] > 0 else "negative"
        )
    
    with col4:
        create_sales_metric_card(
            "Pipeline Value",
            f"${exec_metrics['pipeline_value']:,.0f}",
            f"{exec_metrics['pipeline_change']:+.1f}% vs last period",
            "positive" if exec_metrics['pipeline_change'] > 0 else "negative"
        )
    
    # Revenue trend chart
    st.markdown("---")
    st.markdown("#### 📈 Revenue Trend")
    
    revenue_data = get_revenue_trend_data(date_range)
    
    if PLOTLY_AVAILABLE:
        fig_revenue = px.line(
            revenue_data, 
            x='date', 
            y='revenue',
            title='Daily Revenue Trend',
            labels={'revenue': 'Revenue ($)', 'date': 'Date'}
        )
        fig_revenue.update_layout(height=400)
        st.plotly_chart(fig_revenue, use_container_width=True)
    else:
        st.line_chart(revenue_data.set_index('date')['revenue'])
        st.info("📊 Install Plotly for enhanced interactive charts: pip install plotly")
    
    # Sales funnel
    col_funnel1, col_funnel2 = st.columns(2)
    
    with col_funnel1:
        st.markdown("#### 🔄 Sales Funnel")
        
        funnel_data = get_sales_funnel_data(date_range)
        
        if PLOTLY_AVAILABLE:
            fig_funnel = go.Figure(go.Funnel(
                y=funnel_data['stage'],
                x=funnel_data['count'],
                textinfo="value+percent initial"
            ))
            fig_funnel.update_layout(height=400)
            st.plotly_chart(fig_funnel, use_container_width=True)
        else:
            st.bar_chart(funnel_data.set_index('stage')['count'])
            st.info("📊 Install Plotly for enhanced funnel charts")
    
    with col_funnel2:
        st.markdown("#### 🎯 Goal Progress")
        
        goals_data = get_goals_progress()
        
        for goal in goals_data:
            progress = min(goal['actual'] / goal['target'] * 100, 100)
            
            st.markdown(f"**{goal['name']}**")
            st.progress(progress / 100)
            st.markdown(f"{goal['actual']:,.0f} / {goal['target']:,.0f} ({progress:.1f}%)")
            st.markdown("---")
    
    # Top performing metrics
    st.markdown("#### 🏆 Key Insights")
    
    col_insights1, col_insights2, col_insights3 = st.columns(3)
    
    with col_insights1:
        st.markdown("**🔥 Top Performers:**")
        top_performers = get_top_performers()
        for performer in top_performers:
            st.markdown(f"• {performer['name']}: ${performer['revenue']:,.0f}")
    
    with col_insights2:
        st.markdown("**📊 Best Channels:**")
        top_channels = get_top_channels()
        for channel in top_channels:
            st.markdown(f"• {channel['name']}: {channel['conversions']} conversions")
    
    with col_insights3:
        st.markdown("**⚠️ Areas for Attention:**")
        attention_areas = get_attention_areas()
        for area in attention_areas:
            st.markdown(f"• {area['metric']}: {area['status']}")

def create_sales_analytics_tab():
    """Create detailed sales analytics tab."""
    
    st.markdown("### 📈 Sales Analytics")
    
    # Analytics filters
    col_filter1, col_filter2, col_filter3, col_filter4 = st.columns(4)
    
    with col_filter1:
        time_period = st.selectbox("Time Period", [
            "Last 7 days", "Last 30 days", "Last 90 days", 
            "This quarter", "This year", "Custom range"
        ])
    
    with col_filter2:
        sales_rep = st.selectbox("Sales Rep", [
            "All Reps", "John Smith", "Sarah Johnson", 
            "Mike Wilson", "Emily Davis"
        ])
    
    with col_filter3:
        product_category = st.selectbox("Product Category", [
            "All Products", "Enterprise Solutions", "Professional Services",
            "Software Licenses", "Support & Maintenance"
        ])
    
    with col_filter4:
        lead_source = st.selectbox("Lead Source", [
            "All Sources", "Website", "Referral", "LinkedIn", 
            "Email Campaign", "Trade Show", "Cold Outreach"
        ])
    
    # Sales performance overview
    st.markdown("---")
    st.markdown("#### 💰 Sales Performance Overview")
    
    sales_overview = get_sales_overview_data(time_period, sales_rep, product_category, lead_source)
    
    col_overview1, col_overview2, col_overview3, col_overview4 = st.columns(4)
    
    with col_overview1:
        create_sales_metric_card(
            "Deals Closed",
            str(sales_overview['deals_closed']),
            f"Target: {sales_overview['deals_target']}",
            "positive"
        )
    
    with col_overview2:
        create_sales_metric_card(
            "Win Rate",
            f"{sales_overview['win_rate']:.1f}%",
            f"Industry avg: 20%",
            "positive"
        )
    
    with col_overview3:
        create_sales_metric_card(
            "Avg Deal Size",
            f"${sales_overview['avg_deal_size']:,.0f}",
            f"{sales_overview['deal_size_trend']:+.1f}% vs last period",
            "positive"
        )
    
    with col_overview4:
        create_sales_metric_card(
            "Sales Cycle",
            f"{sales_overview['avg_sales_cycle']:.0f} days",
            f"{sales_overview['cycle_trend']:+.1f} days vs last period",
            "negative" if sales_overview['cycle_trend'] > 0 else "positive"
        )
    
    # Activity and performance charts
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        st.markdown("#### 📊 Monthly Sales Performance")
        
        monthly_data = get_monthly_sales_data()
        
        fig_monthly = make_subplots(
            rows=2, cols=1,
            shared_xaxes=True,
            subplot_titles=('Revenue ($)', 'Deals Closed'),
            vertical_spacing=0.1
        )
        
        fig_monthly.add_trace(
            go.Scatter(x=monthly_data['month'], y=monthly_data['revenue'],
                      mode='lines+markers', name='Revenue'),
            row=1, col=1
        )
        
        fig_monthly.add_trace(
            go.Bar(x=monthly_data['month'], y=monthly_data['deals'],
                  name='Deals Closed'),
            row=2, col=1
        )
        
        fig_monthly.update_layout(height=500, showlegend=False)
        st.plotly_chart(fig_monthly, use_container_width=True)
    
    with col_chart2:
        st.markdown("#### 🎯 Sales Rep Performance")
        
        rep_performance = get_rep_performance_data()
        
        fig_reps = px.bar(
            rep_performance,
            x='rep_name',
            y='revenue',
            color='quota_attainment',
            title='Revenue by Sales Rep',
            labels={'revenue': 'Revenue ($)', 'rep_name': 'Sales Rep'},
            color_continuous_scale='RdYlGn'
        )
        fig_reps.update_layout(height=500)
        st.plotly_chart(fig_reps, use_container_width=True)
    
    # Pipeline analysis
    st.markdown("---")
    st.markdown("#### 🔄 Pipeline Analysis")
    
    pipeline_data = get_pipeline_analysis_data()
    
    col_pipeline1, col_pipeline2 = st.columns(2)
    
    with col_pipeline1:
        st.markdown("**Pipeline by Stage:**")
        
        fig_pipeline = px.pie(
            pipeline_data['by_stage'],
            values='value',
            names='stage',
            title='Pipeline Value by Stage'
        )
        st.plotly_chart(fig_pipeline, use_container_width=True)
    
    with col_pipeline2:
        st.markdown("**Pipeline Velocity:**")
        
        velocity_data = pipeline_data['velocity']
        
        for stage in velocity_data:
            st.markdown(f"**{stage['stage']}:** {stage['avg_days']:.1f} days avg")
            st.progress(min(stage['avg_days'] / 30, 1.0))

def create_automation_reports_tab():
    """Create automation performance reports tab."""
    
    st.markdown("### 🤖 Automation Reports")
    
    # Automation performance metrics
    automation_metrics = get_automation_performance_metrics()
    
    col_auto1, col_auto2, col_auto3, col_auto4 = st.columns(4)
    
    with col_auto1:
        create_sales_metric_card(
            "Workflows Active",
            str(automation_metrics['active_workflows']),
            f"Total: {automation_metrics['total_workflows']}",
            "positive"
        )
    
    with col_auto2:
        create_sales_metric_card(
            "Actions Executed",
            str(automation_metrics['actions_executed']),
            "Last 30 days",
            "positive"
        )
    
    with col_auto3:
        create_sales_metric_card(
            "Success Rate",
            f"{automation_metrics['success_rate']:.1f}%",
            "Workflow execution",
            "positive"
        )
    
    with col_auto4:
        create_sales_metric_card(
            "Time Saved",
            f"{automation_metrics['time_saved']:.1f}h",
            "Manual work avoided",
            "positive"
        )
    
    # Workflow performance breakdown
    st.markdown("---")
    st.markdown("#### 🔄 Workflow Performance")
    
    workflow_performance = get_workflow_performance_data()
    
    if workflow_performance:
        df_workflows = pd.DataFrame(workflow_performance)
        
        # Performance table
        st.dataframe(
            df_workflows[['name', 'executions', 'success_rate', 'avg_execution_time', 'time_saved']],
            column_config={
                'name': 'Workflow Name',
                'executions': st.column_config.NumberColumn('Executions', format='%d'),
                'success_rate': st.column_config.NumberColumn('Success Rate', format='%.1f%%'),
                'avg_execution_time': st.column_config.NumberColumn('Avg Time', format='%.2f sec'),
                'time_saved': st.column_config.NumberColumn('Time Saved', format='%.1f hrs')
            },
            use_container_width=True
        )
        
        # Performance charts
        col_workflow1, col_workflow2 = st.columns(2)
        
        with col_workflow1:
            st.markdown("**Execution Volume:**")
            fig_exec = px.bar(df_workflows, x='name', y='executions', 
                             title='Workflow Executions (Last 30 Days)')
            st.plotly_chart(fig_exec, use_container_width=True)
        
        with col_workflow2:
            st.markdown("**Success Rates:**")
            fig_success = px.bar(df_workflows, x='name', y='success_rate',
                               title='Workflow Success Rates (%)')
            st.plotly_chart(fig_success, use_container_width=True)
    
    # Automation ROI analysis
    st.markdown("---")
    st.markdown("#### 💰 Automation ROI Analysis")
    
    roi_data = get_automation_roi_data()
    
    col_roi1, col_roi2, col_roi3 = st.columns(3)
    
    with col_roi1:
        st.markdown("**Cost Savings:**")
        st.metric("Monthly Savings", f"${roi_data['monthly_savings']:,.0f}")
        st.metric("Annual Projection", f"${roi_data['annual_savings']:,.0f}")
    
    with col_roi2:
        st.markdown("**Efficiency Gains:**")
        st.metric("Tasks Automated", str(roi_data['tasks_automated']))
        st.metric("Avg Time/Task", f"{roi_data['avg_time_per_task']:.1f} min")
    
    with col_roi3:
        st.markdown("**ROI Metrics:**")
        st.metric("Implementation Cost", f"${roi_data['implementation_cost']:,.0f}")
        st.metric("ROI Percentage", f"{roi_data['roi_percentage']:.0f}%")
    
    # Lead nurturing performance
    st.markdown("---")
    st.markdown("#### 📈 Lead Nurturing Performance")
    
    nurturing_data = get_nurturing_performance_data()
    
    if nurturing_data:
        col_nurture1, col_nurture2 = st.columns(2)
        
        with col_nurture1:
            st.markdown("**Sequence Performance:**")
            
            df_sequences = pd.DataFrame(nurturing_data['sequences'])
            
            st.dataframe(
                df_sequences,
                column_config={
                    'name': 'Sequence Name',
                    'enrolled': 'Enrolled Leads',
                    'completed': 'Completed',
                    'conversion_rate': st.column_config.NumberColumn('Conversion Rate', format='%.1f%%')
                },
                use_container_width=True
            )
        
        with col_nurture2:
            st.markdown("**Engagement Metrics:**")
            
            engagement_data = nurturing_data['engagement']
            
            fig_engagement = px.bar(
                engagement_data,
                x='metric',
                y='rate',
                title='Email Engagement Rates (%)',
                color='rate',
                color_continuous_scale='Blues'
            )
            st.plotly_chart(fig_engagement, use_container_width=True)

def create_custom_reports_tab():
    """Create custom reports management tab."""
    
    st.markdown("### 📋 Custom Reports")
    
    # Scheduled reports overview
    st.markdown("#### ⏰ Scheduled Reports")
    
    scheduled_reports = get_scheduled_reports()
    
    if scheduled_reports:
        for report in scheduled_reports:
            with st.expander(f"📊 {report['name']}", expanded=False):
                
                col_report1, col_report2 = st.columns([2, 1])
                
                with col_report1:
                    st.markdown(f"**Type:** {report['type']}")
                    st.markdown(f"**Schedule:** {report['schedule']}")
                    st.markdown(f"**Recipients:** {report['recipients']}")
                    st.markdown(f"**Last Generated:** {report['last_generated']}")
                
                with col_report2:
                    if st.button("▶️ Run Now", key=f"run_{report['id']}"):
                        generate_report(report['id'])
                        create_sales_alert(f"Report '{report['name']}' generated!", "success")
                    
                    if st.button("✏️ Edit", key=f"edit_{report['id']}"):
                        st.session_state.edit_report_id = report['id']
                    
                    if st.button("📧 Send", key=f"send_{report['id']}"):
                        send_report(report['id'])
                        create_sales_alert(f"Report '{report['name']}' sent!", "success")
    else:
        st.info("No scheduled reports configured.")
    
    # Quick report generation
    st.markdown("---")
    st.markdown("#### ⚡ Quick Reports")
    
    col_quick1, col_quick2, col_quick3 = st.columns(3)
    
    with col_quick1:
        if st.button("📊 Sales Summary", use_container_width=True):
            generate_sales_summary_report()
    
    with col_quick2:
        if st.button("🎯 Goal Progress", use_container_width=True):
            generate_goal_progress_report()
    
    with col_quick3:
        if st.button("🤖 Automation Report", use_container_width=True):
            generate_automation_report()
    
    # Report templates
    st.markdown("---")
    st.markdown("#### 📋 Report Templates")
    
    report_templates = get_report_templates()
    
    cols_templates = st.columns(3)
    
    for i, template in enumerate(report_templates):
        with cols_templates[i % 3]:
            st.markdown(f"""
            <div style="border: 2px solid #e5e7eb; border-radius: 10px; padding: 1rem; 
                        background: white; margin: 0.5rem 0;">
                <h4 style="margin-top: 0; color: #374151;">{template['name']}</h4>
                <p style="color: #6b7280; font-size: 0.9rem;">{template['description']}</p>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button(f"📊 Use Template", key=f"template_{template['id']}", use_container_width=True):
                create_report_from_template(template['id'])

def create_report_builder_tab():
    """Create the report builder interface."""
    
    st.markdown("### ⚙️ Report Builder")
    
    st.info("💡 **Tip:** Create custom reports by selecting data sources, metrics, and formatting options.")
    
    with st.form("report_builder"):
        
        # Report basic info
        st.markdown("#### 📝 Report Information")
        
        col_basic1, col_basic2 = st.columns(2)
        
        with col_basic1:
            report_name = st.text_input("Report Name*", placeholder="Monthly Sales Report")
            report_description = st.text_area("Description", placeholder="Describe the purpose of this report")
        
        with col_basic2:
            report_type = st.selectbox("Report Type", [
                "Sales Performance", "Marketing Analytics", "Customer Analytics",
                "Product Performance", "Automation Metrics", "Executive Summary"
            ])
            
            output_format = st.selectbox("Output Format", [
                "PDF Report", "Excel Spreadsheet", "Email Summary", "Dashboard View"
            ])
        
        # Data selection
        st.markdown("---")
        st.markdown("#### 📊 Data Selection")
        
        col_data1, col_data2 = st.columns(2)
        
        with col_data1:
            date_range_type = st.selectbox("Date Range", [
                "Last 30 days", "Last 90 days", "This quarter", 
                "This year", "Custom range", "Relative to run date"
            ])
            
            if date_range_type == "Custom range":
                custom_date_range = st.date_input("Custom Date Range", value=(date.today() - timedelta(days=30), date.today()))
        
        with col_data2:
            data_sources = st.multiselect("Data Sources", [
                "Prospects & Leads", "Sales Opportunities", "Closed Deals",
                "Product Catalog", "Marketing Campaigns", "Workflow Automation",
                "Email Analytics", "Website Analytics"
            ])
            
            grouping = st.selectbox("Group By", [
                "None", "Sales Rep", "Lead Source", "Product Category", 
                "Company Size", "Industry", "Geographic Region"
            ])
        
        # Metrics selection
        st.markdown("---")
        st.markdown("#### 📈 Metrics & KPIs")
        
        available_metrics = [
            "Total Revenue", "Number of Deals", "Conversion Rate", "Average Deal Size",
            "Sales Cycle Length", "Pipeline Value", "Lead Score Average",
            "Email Open Rate", "Email Click Rate", "Automation Success Rate"
        ]
        
        selected_metrics = st.multiselect("Select Metrics", available_metrics)
        
        # Visualization options
        st.markdown("---")
        st.markdown("#### 📊 Visualization Options")
        
        col_viz1, col_viz2 = st.columns(2)
        
        with col_viz1:
            include_charts = st.checkbox("Include Charts", value=True)
            
            if include_charts:
                chart_types = st.multiselect("Chart Types", [
                    "Line Charts", "Bar Charts", "Pie Charts", 
                    "Funnel Charts", "Heatmaps", "Trend Lines"
                ])
        
        with col_viz2:
            include_tables = st.checkbox("Include Data Tables", value=True)
            include_summary = st.checkbox("Include Executive Summary", value=True)
            include_insights = st.checkbox("Include AI Insights", value=False)
        
        # Scheduling options
        st.markdown("---")
        st.markdown("#### ⏰ Scheduling (Optional)")
        
        col_schedule1, col_schedule2 = st.columns(2)
        
        with col_schedule1:
            enable_scheduling = st.checkbox("Enable Automatic Scheduling")
            
            if enable_scheduling:
                schedule_frequency = st.selectbox("Frequency", [
                    "Daily", "Weekly", "Monthly", "Quarterly"
                ])
                
                if schedule_frequency == "Weekly":
                    schedule_day = st.selectbox("Day of Week", [
                        "Monday", "Tuesday", "Wednesday", "Thursday", 
                        "Friday", "Saturday", "Sunday"
                    ])
                elif schedule_frequency == "Monthly":
                    schedule_day = st.number_input("Day of Month", min_value=1, max_value=28, value=1)
        
        with col_schedule2:
            if enable_scheduling:
                schedule_time = st.time_input("Time of Day", value=datetime.strptime("09:00", "%H:%M").time())
                
                recipients = st.text_area("Email Recipients", 
                                        placeholder="email1@company.com\nemail2@company.com",
                                        help="One email per line")
        
        # Form submission
        col_submit1, col_submit2, col_submit3 = st.columns([1, 1, 2])
        
        with col_submit1:
            submitted = st.form_submit_button("💾 Create Report", use_container_width=True)
        
        with col_submit2:
            preview = st.form_submit_button("👁️ Preview", use_container_width=True)
        
        if submitted:
            if report_name and selected_metrics:
                # Create report configuration
                report_config = {
                    'name': report_name,
                    'description': report_description,
                    'type': report_type,
                    'output_format': output_format,
                    'date_range_type': date_range_type,
                    'data_sources': data_sources,
                    'metrics': selected_metrics,
                    'grouping': grouping,
                    'visualization': {
                        'include_charts': include_charts,
                        'chart_types': chart_types if include_charts else [],
                        'include_tables': include_tables,
                        'include_summary': include_summary,
                        'include_insights': include_insights
                    },
                    'scheduling': {
                        'enabled': enable_scheduling,
                        'frequency': schedule_frequency if enable_scheduling else None,
                        'day': schedule_day if enable_scheduling else None,
                        'time': str(schedule_time) if enable_scheduling else None,
                        'recipients': recipients.split('\n') if enable_scheduling and recipients else []
                    }
                }
                
                success = save_custom_report(report_config)
                
                if success:
                    create_sales_alert(f"Report '{report_name}' created successfully!", "success")
                    st.rerun()
                else:
                    create_sales_alert("Error creating report. Please try again.", "error")
            else:
                create_sales_alert("Please fill in report name and select at least one metric.", "warning")
        
        if preview:
            if report_name and selected_metrics:
                create_report_preview(report_name, selected_metrics, data_sources)
            else:
                create_sales_alert("Please fill in report name and select metrics to preview.", "warning")

def create_report_preview(report_name: str, metrics: List[str], data_sources: List[str]):
    """Create a preview of the report."""
    
    st.markdown("---")
    st.markdown("#### 👁️ Report Preview")
    
    with st.expander("Preview Report", expanded=True):
        
        st.markdown(f"# {report_name}")
        st.markdown(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        st.markdown(f"**Period:** {(date.today() - timedelta(days=30)).strftime('%Y-%m-%d')} to {date.today().strftime('%Y-%m-%d')}")
        
        st.markdown("---")
        st.markdown("## Executive Summary")
        st.markdown("This report provides insights into key performance metrics for the selected period.")
        
        st.markdown("---")
        st.markdown("## Key Metrics")
        
        # Mock preview data
        preview_data = generate_preview_data(metrics)
        
        cols = st.columns(min(len(preview_data), 4))
        
        for i, (metric, value) in enumerate(preview_data.items()):
            with cols[i % 4]:
                create_sales_metric_card(metric, str(value), "Sample data", "positive")
        
        st.markdown("---")
        st.markdown("## Charts & Visualizations")
        st.info("📊 Charts will be generated based on actual data when report is run.")
        
        st.markdown("---")
        st.markdown("## Data Tables")
        st.info("📋 Detailed data tables will be included based on selected data sources.")

# Helper functions for data retrieval and processing

def get_executive_metrics(date_range) -> Dict:
    """Get executive dashboard metrics."""
    return {
        'total_revenue': 125000,
        'revenue_change': 12.5,
        'new_customers': 18,
        'customers_change': 8.2,
        'conversion_rate': 24.3,
        'conversion_change': 2.1,
        'pipeline_value': 340000,
        'pipeline_change': 15.7
    }

def get_revenue_trend_data(date_range):
    """Get revenue trend data for charting."""
    dates = pd.date_range(start=date_range[0], end=date_range[1], freq='D')
    return pd.DataFrame({
        'date': dates,
        'revenue': [3000 + i * 100 + (i % 7) * 500 for i in range(len(dates))]
    })

def get_sales_funnel_data(date_range):
    """Get sales funnel data."""
    return pd.DataFrame({
        'stage': ['Leads', 'Qualified', 'Proposal', 'Negotiation', 'Closed Won'],
        'count': [1000, 500, 200, 100, 45]
    })

def get_goals_progress():
    """Get goals progress data."""
    return [
        {'name': 'Monthly Revenue', 'actual': 125000, 'target': 150000},
        {'name': 'New Customers', 'actual': 18, 'target': 25},
        {'name': 'Pipeline Value', 'actual': 340000, 'target': 400000}
    ]

def get_top_performers():
    """Get top performing sales reps."""
    return [
        {'name': 'Sarah Johnson', 'revenue': 45000},
        {'name': 'Mike Wilson', 'revenue': 38000},
        {'name': 'Emily Davis', 'revenue': 32000}
    ]

def get_top_channels():
    """Get top performing channels."""
    return [
        {'name': 'LinkedIn', 'conversions': 12},
        {'name': 'Website', 'conversions': 8},
        {'name': 'Referrals', 'conversions': 6}
    ]

def get_attention_areas():
    """Get areas needing attention."""
    return [
        {'metric': 'Sales Cycle Length', 'status': '15% longer than target'},
        {'metric': 'Lead Response Time', 'status': 'Averaging 4+ hours'},
        {'metric': 'Email Open Rate', 'status': 'Below industry average'}
    ]

# Placeholder functions for remaining features
def get_sales_overview_data(time_period, sales_rep, product_category, lead_source): return {
    'deals_closed': 23, 'deals_target': 30, 'win_rate': 28.5, 'avg_deal_size': 5500, 
    'deal_size_trend': 8.2, 'avg_sales_cycle': 28, 'cycle_trend': -3.5
}
def get_monthly_sales_data(): return pd.DataFrame({
    'month': ['Jan', 'Feb', 'Mar', 'Apr', 'May'],
    'revenue': [45000, 52000, 48000, 61000, 58000],
    'deals': [12, 15, 13, 18, 16]
})
def get_rep_performance_data(): return pd.DataFrame({
    'rep_name': ['Sarah J.', 'Mike W.', 'Emily D.', 'John S.'],
    'revenue': [45000, 38000, 32000, 28000],
    'quota_attainment': [112, 95, 80, 70]
})
def get_pipeline_analysis_data(): return {
    'by_stage': pd.DataFrame({
        'stage': ['Qualified', 'Proposal', 'Negotiation', 'Closing'],
        'value': [150000, 120000, 80000, 60000]
    }),
    'velocity': [
        {'stage': 'Lead to Qualified', 'avg_days': 3.5},
        {'stage': 'Qualified to Proposal', 'avg_days': 12.2},
        {'stage': 'Proposal to Close', 'avg_days': 18.7}
    ]
}
def get_automation_performance_metrics(): return {
    'active_workflows': 12, 'total_workflows': 15, 'actions_executed': 1247,
    'success_rate': 94.2, 'time_saved': 156.3
}
def get_workflow_performance_data(): return [
    {'name': 'Welcome New Leads', 'executions': 245, 'success_rate': 98.0, 'avg_execution_time': 2.3, 'time_saved': 45.2},
    {'name': 'Hot Lead Alert', 'executions': 156, 'success_rate': 95.5, 'avg_execution_time': 1.8, 'time_saved': 28.6}
]
def get_automation_roi_data(): return {
    'monthly_savings': 8500, 'annual_savings': 102000, 'tasks_automated': 1247,
    'avg_time_per_task': 4.5, 'implementation_cost': 25000, 'roi_percentage': 340
}
def get_nurturing_performance_data(): return {
    'sequences': [
        {'name': 'Welcome Series', 'enrolled': 145, 'completed': 112, 'conversion_rate': 18.2},
        {'name': 'Product Demo', 'enrolled': 89, 'completed': 67, 'conversion_rate': 24.7}
    ],
    'engagement': pd.DataFrame({
        'metric': ['Open Rate', 'Click Rate', 'Reply Rate'],
        'rate': [28.4, 12.6, 5.8]
    })
}
def get_scheduled_reports(): return []
def get_report_templates(): return [
    {'id': 1, 'name': 'Executive Summary', 'description': 'High-level KPIs and trends'},
    {'id': 2, 'name': 'Sales Performance', 'description': 'Detailed sales metrics and analysis'},
    {'id': 3, 'name': 'Marketing ROI', 'description': 'Campaign performance and attribution'}
]
def generate_report(report_id): pass
def send_report(report_id): pass
def generate_sales_summary_report(): create_sales_alert("Sales summary report generated!", "success")
def generate_goal_progress_report(): create_sales_alert("Goal progress report generated!", "success")
def generate_automation_report(): create_sales_alert("Automation report generated!", "success")
def create_report_from_template(template_id): create_sales_alert("Report created from template!", "success")
def save_custom_report(config): return True
def generate_preview_data(metrics): return {metric: f"{100 + i * 25:,}" for i, metric in enumerate(metrics)}

if __name__ == "__main__":
    create_reporting_dashboard()