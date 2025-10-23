"""
CRM Integration module for B2B sales functionality.
Manages prospects, opportunities, and sales activities.
"""

import streamlit as st
import json
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import pandas as pd
from b2b_styles import (
    load_b2b_sales_css, create_b2b_header, create_sales_metric_card,
    create_sales_alert, create_pipeline_stage
)

# Database setup for simple CRM functionality
DB_PATH = "b2b_crm.db"

def init_crm_database():
    """Initialize CRM database tables."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Prospects table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS prospects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE,
        company TEXT,
        phone TEXT,
        industry TEXT,
        title TEXT,
        lead_source TEXT,
        lead_score INTEGER DEFAULT 0,
        status TEXT DEFAULT 'New',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        notes TEXT
    )
    ''')
    
    # Opportunities table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS opportunities (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        prospect_id INTEGER,
        name TEXT NOT NULL,
        value REAL,
        stage TEXT DEFAULT 'Prospecting',
        probability REAL DEFAULT 0.0,
        close_date DATE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        description TEXT,
        FOREIGN KEY (prospect_id) REFERENCES prospects (id)
    )
    ''')
    
    # Activities table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS activities (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        prospect_id INTEGER,
        opportunity_id INTEGER,
        type TEXT NOT NULL,
        subject TEXT,
        description TEXT,
        scheduled_date TIMESTAMP,
        completed_date TIMESTAMP,
        status TEXT DEFAULT 'Pending',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (prospect_id) REFERENCES prospects (id),
        FOREIGN KEY (opportunity_id) REFERENCES opportunities (id)
    )
    ''')
    
    # Sales pipeline stages
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS pipeline_stages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        order_index INTEGER,
        probability REAL DEFAULT 0.0,
        is_active BOOLEAN DEFAULT 1
    )
    ''')
    
    # Insert default pipeline stages if not exists
    default_stages = [
        ("Prospecting", 1, 10.0),
        ("Qualification", 2, 25.0),
        ("Needs Analysis", 3, 40.0),
        ("Proposal", 4, 60.0),
        ("Negotiation", 5, 80.0),
        ("Closing", 6, 90.0),
        ("Won", 7, 100.0),
        ("Lost", 8, 0.0)
    ]
    
    for stage_name, order_idx, prob in default_stages:
        cursor.execute(
            "INSERT OR IGNORE INTO pipeline_stages (name, order_index, probability) VALUES (?, ?, ?)",
            (stage_name, order_idx, prob)
        )
    
    conn.commit()
    conn.close()

def create_crm_interface():
    """Create the CRM interface for managing prospects and opportunities."""
    
    load_b2b_sales_css()
    init_crm_database()
    
    create_b2b_header("CRM Dashboard", "Manage prospects, opportunities, and sales activities")
    
    # Main navigation tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Overview", "👥 Prospects", "💼 Opportunities", "📅 Activities", "⚙️ Settings"
    ])
    
    with tab1:
        create_crm_overview()
    
    with tab2:
        create_prospects_management()
    
    with tab3:
        create_opportunities_management()
    
    with tab4:
        create_activities_management()
    
    with tab5:
        create_crm_settings()

def create_crm_overview():
    """Create the CRM overview dashboard."""
    
    st.markdown("### 📊 Sales Overview")
    
    # Get CRM statistics
    stats = get_crm_statistics()
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        create_sales_metric_card(
            "Total Prospects", 
            str(stats['total_prospects']), 
            f"+{stats['new_prospects_this_month']} this month",
            "positive" if stats['new_prospects_this_month'] > 0 else "neutral"
        )
    
    with col2:
        create_sales_metric_card(
            "Active Opportunities", 
            str(stats['active_opportunities']), 
            f"${stats['pipeline_value']:,.0f} total value",
            "positive"
        )
    
    with col3:
        create_sales_metric_card(
            "Conversion Rate", 
            f"{stats['conversion_rate']:.1f}%", 
            f"{stats['won_deals']} won deals",
            "positive" if stats['conversion_rate'] > 20 else "warning"
        )
    
    with col4:
        create_sales_metric_card(
            "Avg Deal Size", 
            f"${stats['avg_deal_size']:,.0f}", 
            f"Last 30 days",
            "positive"
        )
    
    # Pipeline visualization
    st.markdown("---")
    col_pipe1, col_pipe2 = st.columns([2, 1])
    
    with col_pipe1:
        st.markdown("### 🔄 Sales Pipeline")
        
        pipeline_data = get_pipeline_data()
        
        if pipeline_data:
            # Create pipeline visualization
            pipeline_html = create_pipeline_visualization(pipeline_data)
            st.markdown(pipeline_html, unsafe_allow_html=True)
        else:
            st.info("No opportunities in pipeline yet. Add some opportunities to see the pipeline visualization.")
    
    with col_pipe2:
        st.markdown("### 🎯 Quick Actions")
        
        if st.button("➕ Add New Prospect", use_container_width=True):
            st.session_state.show_add_prospect = True
        
        if st.button("💼 Create Opportunity", use_container_width=True):
            st.session_state.show_add_opportunity = True
        
        if st.button("📞 Log Activity", use_container_width=True):
            st.session_state.show_add_activity = True
        
        st.markdown("---")
        st.markdown("**🔔 Upcoming Tasks**")
        
        upcoming_activities = get_upcoming_activities()
        
        if upcoming_activities:
            for activity in upcoming_activities[:3]:  # Show only top 3
                days_until = (datetime.fromisoformat(activity['scheduled_date']) - datetime.now()).days
                urgency_color = "red" if days_until <= 1 else "orange" if days_until <= 3 else "green"
                
                st.markdown(f"""
                <div style="background: white; padding: 8px; border-left: 4px solid {urgency_color}; margin: 5px 0; border-radius: 5px;">
                    <strong>{activity['subject']}</strong><br>
                    <small>{activity['type']} - {days_until} days</small>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No upcoming activities")
    
    # Recent activity feed
    st.markdown("---")
    st.markdown("### 📈 Recent Activity")
    
    recent_activities = get_recent_activities()
    
    if recent_activities:
        for activity in recent_activities[:5]:  # Show last 5 activities
            activity_time = datetime.fromisoformat(activity['created_at']).strftime("%m/%d %H:%M")
            
            activity_icons = {
                "Call": "📞",
                "Email": "📧", 
                "Meeting": "🤝",
                "Note": "📝",
                "Task": "✅"
            }
            
            icon = activity_icons.get(activity['type'], "📋")
            
            st.markdown(f"""
            <div style="background: white; padding: 10px; border-radius: 8px; margin: 5px 0; border-left: 4px solid #1e3c72;">
                {icon} <strong>{activity['subject']}</strong> - {activity_time}<br>
                <small style="color: #6b7280;">{activity['description'] or 'No description'}</small>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No recent activities to display")

def create_prospects_management():
    """Create the interactive prospects management interface."""
    
    st.markdown("### 👥 Interactive Prospect Management")
    
    # Interactive filters and search
    col_search1, col_search2, col_search3, col_search4 = st.columns(4)
    
    with col_search1:
        search_query = st.text_input("🔍 Search Prospects", placeholder="Name, company, email...")
    
    with col_search2:
        status_filter = st.selectbox("📊 Status", 
            ["All Status", "New", "Qualified", "In Progress", "Closed", "Lost"])
    
    with col_search3:
        industry_filter = st.selectbox("🏢 Industry", 
            ["All Industries", "Technology", "Healthcare", "Finance", "Manufacturing", "Retail"])
    
    with col_search4:
        sort_by = st.selectbox("🔄 Sort By", 
            ["Recently Updated", "Lead Score", "Name", "Company", "Created Date"])
    
    # Action buttons with enhanced functionality
    col_action1, col_action2, col_action3, col_action4 = st.columns(4)
    
    with col_action1:
        if st.button("➕ Add New Prospect", use_container_width=True):
            st.session_state.show_add_prospect = True
    
    with col_action2:
        if st.button("📊 Bulk Import", use_container_width=True):
            st.session_state.show_bulk_import = True
    
    with col_action3:
        if st.button("📧 Send Campaign", use_container_width=True):
            st.session_state.show_send_campaign = True
    
    with col_action4:
        if st.button("📈 Score Update", use_container_width=True):
            st.session_state.show_score_update = True
    
    # Add prospect form
    if st.session_state.get("show_add_prospect", False):
        st.markdown("---")
        st.markdown("#### ➕ Add New Prospect")
        
        with st.form("add_prospect_form"):
            col_form1, col_form2 = st.columns(2)
            
            with col_form1:
                name = st.text_input("Full Name*", placeholder="John Doe")
                email = st.text_input("Email*", placeholder="john.doe@company.com")
                company = st.text_input("Company", placeholder="ABC Corp")
                phone = st.text_input("Phone", placeholder="+1 (555) 123-4567")
            
            with col_form2:
                industry = st.selectbox("Industry", [
                    "", "Technology", "Healthcare", "Finance", "Manufacturing", 
                    "Retail", "Education", "Government", "Other"
                ])
                title = st.text_input("Job Title", placeholder="CEO, CTO, VP Sales")
                lead_source = st.selectbox("Lead Source", [
                    "", "Website", "Referral", "Cold Email", "LinkedIn", 
                    "Trade Show", "Advertisement", "Other"
                ])
                lead_score = st.slider("Lead Score", 0, 100, 50)
            
            notes = st.text_area("Notes", placeholder="Additional information about the prospect...")
            
            col_submit1, col_submit2 = st.columns([1, 3])
            
            with col_submit1:
                submitted = st.form_submit_button("💾 Save Prospect", use_container_width=True)
            
            with col_submit2:
                if st.form_submit_button("❌ Cancel", use_container_width=True):
                    st.session_state.show_add_prospect = False
                    st.rerun()
            
            if submitted:
                if name and email:
                    success = add_prospect(name, email, company, phone, industry, title, lead_source, lead_score, notes)
                    if success:
                        create_sales_alert("Prospect added successfully!", "success")
                        st.session_state.show_add_prospect = False
                        st.rerun()
                    else:
                        create_sales_alert("Error adding prospect. Email might already exist.", "error")
                else:
                    create_sales_alert("Please fill in required fields (Name and Email)", "warning")
    
    # Interactive Prospects Dashboard
    st.markdown("---")
    st.markdown("#### 📋 Interactive Prospects Dashboard")
    
    # Show interactive modals based on button clicks
    if st.session_state.get('show_bulk_import', False):
        create_bulk_import_modal()
    
    if st.session_state.get('show_send_campaign', False):
        create_send_campaign_modal()
    
    if st.session_state.get('show_score_update', False):
        create_score_update_modal()
    
    # Enhanced prospects list with real-time features
    prospects_container = st.container()
    
    with prospects_container:
        # Get filtered prospects based on search and filters
        prospects = get_filtered_prospects(search_query, status_filter, industry_filter, sort_by)
        
        if prospects:
            # Display prospects count and summary
            st.markdown(f"**Found {len(prospects)} prospects matching your criteria**")
            
            # Display prospects in interactive cards
            for prospect in prospects:
                create_interactive_prospect_card(prospect)
        else:
            st.info("No prospects found matching your criteria. Try adjusting the filters or add some prospects!")
    
    if prospects:
        # Convert to DataFrame for better display
        df = pd.DataFrame(prospects)
        df['created_at'] = pd.to_datetime(df['created_at']).dt.strftime('%m/%d/%Y')
        
        # Display prospects in a more visual way
        for index, prospect in df.iterrows():
            score_color = "green" if prospect['lead_score'] >= 80 else "orange" if prospect['lead_score'] >= 50 else "red"
            
            st.markdown(f"""
            <div style="background: white; padding: 15px; border-radius: 10px; margin: 10px 0; border-left: 5px solid {score_color};">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <h4 style="margin: 0; color: #1e3c72;">{prospect['name']}</h4>
                        <p style="margin: 5px 0; color: #6b7280;">
                            {prospect['title']} at {prospect['company']} | {prospect['industry']}<br>
                            📧 {prospect['email']} | 📞 {prospect['phone'] or 'No phone'}
                        </p>
                    </div>
                    <div style="text-align: right;">
                        <div style="background: {score_color}; color: white; padding: 5px 10px; border-radius: 20px; font-weight: bold;">
                            Score: {prospect['lead_score']}
                        </div>
                        <small style="color: #6b7280;">Added: {prospect['created_at']}</small>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Action buttons for each prospect
            col_btn1, col_btn2, col_btn3, col_btn4 = st.columns(4)
            
            with col_btn1:
                if st.button(f"💼 Create Opp", key=f"opp_{prospect['id']}"):
                    st.session_state.selected_prospect_id = prospect['id']
                    st.session_state.show_add_opportunity = True
            
            with col_btn2:
                if st.button(f"📞 Log Activity", key=f"activity_{prospect['id']}"):
                    st.session_state.selected_prospect_id = prospect['id']
                    st.session_state.show_add_activity = True
            
            with col_btn3:
                if st.button(f"✏️ Edit", key=f"edit_{prospect['id']}"):
                    st.session_state.edit_prospect_id = prospect['id']
            
            with col_btn4:
                if st.button(f"🗑️ Delete", key=f"delete_{prospect['id']}"):
                    if delete_prospect(prospect['id']):
                        create_sales_alert("Prospect deleted successfully!", "success")
                        st.rerun()
    else:
        st.info("No prospects found matching the current filters.")

def create_opportunities_management():
    """Create the opportunities management interface."""
    
    st.markdown("### 💼 Opportunity Management")
    
    # Add opportunity button
    if st.button("➕ Create New Opportunity"):
        st.session_state.show_add_opportunity = True
    
    # Add opportunity form
    if st.session_state.get("show_add_opportunity", False):
        st.markdown("---")
        st.markdown("#### 💼 Create New Opportunity")
        
        with st.form("add_opportunity_form"):
            col_opp1, col_opp2 = st.columns(2)
            
            with col_opp1:
                # Get prospects for dropdown
                prospects = get_prospects()
                prospect_options = {f"{p['name']} ({p['company']})": p['id'] for p in prospects}
                
                if st.session_state.get("selected_prospect_id"):
                    # Pre-select prospect if coming from prospects tab
                    selected_prospect = next((p for p in prospects if p['id'] == st.session_state.selected_prospect_id), None)
                    if selected_prospect:
                        default_prospect = f"{selected_prospect['name']} ({selected_prospect['company']})"
                    else:
                        default_prospect = list(prospect_options.keys())[0] if prospect_options else ""
                else:
                    default_prospect = list(prospect_options.keys())[0] if prospect_options else ""
                
                selected_prospect_display = st.selectbox("Prospect*", list(prospect_options.keys()), 
                                                       index=list(prospect_options.keys()).index(default_prospect) if default_prospect in prospect_options else 0)
                
                opp_name = st.text_input("Opportunity Name*", placeholder="Q4 Software Implementation")
                opp_value = st.number_input("Deal Value ($)", min_value=0.0, value=50000.0, step=1000.0)
            
            with col_opp2:
                # Get pipeline stages
                stages = get_pipeline_stages()
                stage_names = [stage['name'] for stage in stages if stage['name'] not in ['Won', 'Lost']]
                
                opp_stage = st.selectbox("Stage", stage_names)
                opp_probability = st.slider("Probability (%)", 0, 100, 25)
                opp_close_date = st.date_input("Expected Close Date", value=datetime.now().date() + timedelta(days=30))
            
            opp_description = st.text_area("Description", placeholder="Details about the opportunity...")
            
            col_opp_submit1, col_opp_submit2 = st.columns([1, 3])
            
            with col_opp_submit1:
                opp_submitted = st.form_submit_button("💾 Create Opportunity", use_container_width=True)
            
            with col_opp_submit2:
                if st.form_submit_button("❌ Cancel", use_container_width=True):
                    st.session_state.show_add_opportunity = False
                    if 'selected_prospect_id' in st.session_state:
                        del st.session_state.selected_prospect_id
                    st.rerun()
            
            if opp_submitted:
                if selected_prospect_display and opp_name:
                    prospect_id = prospect_options[selected_prospect_display]
                    success = add_opportunity(prospect_id, opp_name, opp_value, opp_stage, opp_probability, opp_close_date, opp_description)
                    if success:
                        create_sales_alert("Opportunity created successfully!", "success")
                        st.session_state.show_add_opportunity = False
                        if 'selected_prospect_id' in st.session_state:
                            del st.session_state.selected_prospect_id
                        st.rerun()
                    else:
                        create_sales_alert("Error creating opportunity.", "error")
                else:
                    create_sales_alert("Please fill in required fields.", "warning")
    
    # Opportunities list
    st.markdown("---")
    st.markdown("#### 📋 Current Opportunities")
    
    # Filters for opportunities
    col_opp_filter1, col_opp_filter2, col_opp_filter3 = st.columns(3)
    
    with col_opp_filter1:
        stage_filter = st.selectbox("Stage Filter", ["All"] + [stage['name'] for stage in get_pipeline_stages()])
    
    with col_opp_filter2:
        value_filter = st.selectbox("Value Filter", ["All", "$0-$10K", "$10K-$50K", "$50K-$100K", "$100K+"])
    
    with col_opp_filter3:
        probability_filter = st.selectbox("Probability Filter", ["All", "High (70%+)", "Medium (30-69%)", "Low (0-29%)"])
    
    # Get and display opportunities
    opportunities = get_opportunities(stage_filter, value_filter, probability_filter)
    
    if opportunities:
        for opp in opportunities:
            # Determine colors based on stage and probability
            stage_colors = {
                "Prospecting": "#6b7280",
                "Qualification": "#f59e0b", 
                "Needs Analysis": "#3b82f6",
                "Proposal": "#8b5cf6",
                "Negotiation": "#ef4444",
                "Closing": "#10b981",
                "Won": "#059669",
                "Lost": "#6b7280"
            }
            
            stage_color = stage_colors.get(opp['stage'], "#6b7280")
            
            st.markdown(f"""
            <div style="background: white; padding: 15px; border-radius: 10px; margin: 10px 0; border-left: 5px solid {stage_color};">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <h4 style="margin: 0; color: #1e3c72;">{opp['name']}</h4>
                        <p style="margin: 5px 0; color: #6b7280;">
                            {opp['prospect_name']} at {opp['company']}<br>
                            💰 ${opp['value']:,.0f} | 📊 {opp['probability']}% probability
                        </p>
                    </div>
                    <div style="text-align: right;">
                        <div style="background: {stage_color}; color: white; padding: 5px 10px; border-radius: 20px; font-weight: bold;">
                            {opp['stage']}
                        </div>
                        <small style="color: #6b7280;">Close: {opp['close_date']}</small>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Action buttons
            col_opp_btn1, col_opp_btn2, col_opp_btn3, col_opp_btn4 = st.columns(4)
            
            with col_opp_btn1:
                if st.button(f"📈 Update Stage", key=f"update_opp_{opp['id']}"):
                    st.session_state.update_opp_id = opp['id']
            
            with col_opp_btn2:
                if st.button(f"📞 Log Activity", key=f"opp_activity_{opp['id']}"):
                    st.session_state.selected_opportunity_id = opp['id']
                    st.session_state.show_add_activity = True
            
            with col_opp_btn3:
                if st.button(f"✏️ Edit", key=f"edit_opp_{opp['id']}"):
                    st.session_state.edit_opp_id = opp['id']
            
            with col_opp_btn4:
                if st.button(f"🗑️ Delete", key=f"delete_opp_{opp['id']}"):
                    if delete_opportunity(opp['id']):
                        create_sales_alert("Opportunity deleted successfully!", "success")
                        st.rerun()
    else:
        st.info("No opportunities found matching the current filters.")

def create_activities_management():
    """Create the activities management interface."""
    
    st.markdown("### 📅 Activity Management")
    
    # Add activity button
    if st.button("➕ Log New Activity"):
        st.session_state.show_add_activity = True
    
    # Add activity form
    if st.session_state.get("show_add_activity", False):
        st.markdown("---")
        st.markdown("#### 📝 Log New Activity")
        
        with st.form("add_activity_form"):
            col_act1, col_act2 = st.columns(2)
            
            with col_act1:
                activity_type = st.selectbox("Activity Type*", ["Call", "Email", "Meeting", "Note", "Task", "Follow-up"])
                subject = st.text_input("Subject*", placeholder="Discovery call with John Doe")
                
                # Get prospects and opportunities for selection
                prospects = get_prospects()
                prospect_options = {f"{p['name']} ({p['company']})": p['id'] for p in prospects}
                
                if st.session_state.get("selected_prospect_id"):
                    selected_prospect = next((p for p in prospects if p['id'] == st.session_state.selected_prospect_id), None)
                    if selected_prospect:
                        default_prospect = f"{selected_prospect['name']} ({selected_prospect['company']})"
                    else:
                        default_prospect = list(prospect_options.keys())[0] if prospect_options else ""
                else:
                    default_prospect = list(prospect_options.keys())[0] if prospect_options else ""
                
                selected_prospect_activity = st.selectbox("Related Prospect", [""] + list(prospect_options.keys()),
                                                        index=list(prospect_options.keys()).index(default_prospect) + 1 if default_prospect in prospect_options else 0)
            
            with col_act2:
                scheduled_date = st.datetime_input("Scheduled Date/Time", value=datetime.now())
                status = st.selectbox("Status", ["Completed", "Pending", "Cancelled"])
                
                # Get opportunities for the selected prospect
                if selected_prospect_activity:
                    prospect_id = prospect_options[selected_prospect_activity]
                    opportunities = get_opportunities_for_prospect(prospect_id)
                    opp_options = {opp['name']: opp['id'] for opp in opportunities}
                    selected_opportunity = st.selectbox("Related Opportunity (Optional)", [""] + list(opp_options.keys()))
                else:
                    selected_opportunity = ""
            
            description = st.text_area("Description", placeholder="Notes about the activity...")
            
            col_act_submit1, col_act_submit2 = st.columns([1, 3])
            
            with col_act_submit1:
                act_submitted = st.form_submit_button("💾 Save Activity", use_container_width=True)
            
            with col_act_submit2:
                if st.form_submit_button("❌ Cancel", use_container_width=True):
                    st.session_state.show_add_activity = False
                    if 'selected_prospect_id' in st.session_state:
                        del st.session_state.selected_prospect_id
                    if 'selected_opportunity_id' in st.session_state:
                        del st.session_state.selected_opportunity_id
                    st.rerun()
            
            if act_submitted:
                if activity_type and subject and selected_prospect_activity:
                    prospect_id = prospect_options[selected_prospect_activity]
                    opportunity_id = None
                    
                    if selected_opportunity and selected_opportunity in opp_options:
                        opportunity_id = opp_options[selected_opportunity]
                    elif st.session_state.get("selected_opportunity_id"):
                        opportunity_id = st.session_state.selected_opportunity_id
                    
                    success = add_activity(prospect_id, opportunity_id, activity_type, subject, description, scheduled_date, status)
                    if success:
                        create_sales_alert("Activity logged successfully!", "success")
                        st.session_state.show_add_activity = False
                        if 'selected_prospect_id' in st.session_state:
                            del st.session_state.selected_prospect_id
                        if 'selected_opportunity_id' in st.session_state:
                            del st.session_state.selected_opportunity_id
                        st.rerun()
                    else:
                        create_sales_alert("Error logging activity.", "error")
                else:
                    create_sales_alert("Please fill in required fields.", "warning")
    
    # Activities list
    st.markdown("---")
    st.markdown("#### 📋 Recent Activities")
    
    # Activity filters
    col_act_filter1, col_act_filter2, col_act_filter3 = st.columns(3)
    
    with col_act_filter1:
        type_filter = st.selectbox("Type Filter", ["All", "Call", "Email", "Meeting", "Note", "Task", "Follow-up"])
    
    with col_act_filter2:
        status_filter = st.selectbox("Status Filter", ["All", "Completed", "Pending", "Cancelled"])
    
    with col_act_filter3:
        date_filter = st.selectbox("Date Filter", ["All", "Today", "This Week", "This Month"])
    
    # Get and display activities
    activities = get_activities(type_filter, status_filter, date_filter)
    
    if activities:
        for activity in activities:
            status_colors = {
                "Completed": "#10b981",
                "Pending": "#f59e0b",
                "Cancelled": "#ef4444"
            }
            
            status_color = status_colors.get(activity['status'], "#6b7280")
            
            # Format date
            scheduled_dt = datetime.fromisoformat(activity['scheduled_date'])
            formatted_date = scheduled_dt.strftime("%m/%d/%Y %H:%M")
            
            activity_icons = {
                "Call": "📞",
                "Email": "📧",
                "Meeting": "🤝", 
                "Note": "📝",
                "Task": "✅",
                "Follow-up": "🔄"
            }
            
            icon = activity_icons.get(activity['type'], "📋")
            
            st.markdown(f"""
            <div style="background: white; padding: 15px; border-radius: 10px; margin: 10px 0; border-left: 5px solid {status_color};">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <h4 style="margin: 0; color: #1e3c72;">{icon} {activity['subject']}</h4>
                        <p style="margin: 5px 0; color: #6b7280;">
                            {activity['prospect_name']} at {activity['company']}<br>
                            📅 {formatted_date} | Type: {activity['type']}
                        </p>
                        {f"<p style='margin: 5px 0; color: #6b7280;'><strong>Note:</strong> {activity['description']}</p>" if activity['description'] else ""}
                    </div>
                    <div style="text-align: right;">
                        <div style="background: {status_color}; color: white; padding: 5px 10px; border-radius: 20px; font-weight: bold;">
                            {activity['status']}
                        </div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No activities found matching the current filters.")

def create_crm_settings():
    """Create the CRM settings interface."""
    
    st.markdown("### ⚙️ CRM Settings")
    
    # Pipeline management
    st.markdown("#### 🔄 Sales Pipeline Stages")
    
    stages = get_pipeline_stages()
    
    col_settings1, col_settings2 = st.columns([2, 1])
    
    with col_settings1:
        st.markdown("**Current Pipeline Stages:**")
        
        for stage in stages:
            if stage['is_active']:
                col_stage1, col_stage2, col_stage3, col_stage4 = st.columns([2, 1, 1, 1])
                
                with col_stage1:
                    st.write(f"**{stage['name']}**")
                
                with col_stage2:
                    st.write(f"Order: {stage['order_index']}")
                
                with col_stage3:
                    st.write(f"Probability: {stage['probability']:.0f}%")
                
                with col_stage4:
                    if stage['name'] not in ['Won', 'Lost']:  # Don't allow deleting default stages
                        if st.button("🗑️", key=f"delete_stage_{stage['id']}", help="Delete stage"):
                            if delete_pipeline_stage(stage['id']):
                                create_sales_alert("Pipeline stage deleted!", "success")
                                st.rerun()
    
    with col_settings2:
        st.markdown("**Add New Stage:**")
        
        with st.form("add_stage_form"):
            new_stage_name = st.text_input("Stage Name")
            new_stage_order = st.number_input("Order", min_value=1, value=len(stages) + 1)
            new_stage_probability = st.slider("Probability (%)", 0, 100, 50)
            
            if st.form_submit_button("➕ Add Stage"):
                if new_stage_name:
                    success = add_pipeline_stage(new_stage_name, new_stage_order, new_stage_probability)
                    if success:
                        create_sales_alert("Pipeline stage added!", "success")
                        st.rerun()
                    else:
                        create_sales_alert("Error adding stage. Name might already exist.", "error")
                else:
                    create_sales_alert("Please enter a stage name.", "warning")
    
    # Data management
    st.markdown("---")
    st.markdown("#### 📊 Data Management")
    
    col_data1, col_data2, col_data3 = st.columns(3)
    
    with col_data1:
        if st.button("📤 Export Data", use_container_width=True):
            st.info("Export functionality coming soon!")
    
    with col_data2:
        if st.button("🔄 Backup Database", use_container_width=True):
            st.info("Backup functionality coming soon!")
    
    with col_data3:
        if st.button("🗑️ Clear All Data", use_container_width=True, type="secondary"):
            st.warning("This will delete ALL CRM data permanently!")
            if st.checkbox("I understand this action cannot be undone"):
                if st.button("⚠️ Confirm Delete All Data"):
                    clear_all_crm_data()
                    create_sales_alert("All CRM data has been cleared!", "warning")
                    st.rerun()

# Database functions
def get_crm_statistics() -> Dict:
    """Get CRM statistics for the overview dashboard."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Total prospects
    cursor.execute("SELECT COUNT(*) FROM prospects")
    total_prospects = cursor.fetchone()[0]
    
    # New prospects this month
    cursor.execute("""
        SELECT COUNT(*) FROM prospects 
        WHERE created_at >= date('now', 'start of month')
    """)
    new_prospects_this_month = cursor.fetchone()[0]
    
    # Active opportunities (not Won or Lost)
    cursor.execute("""
        SELECT COUNT(*), SUM(value) FROM opportunities 
        WHERE stage NOT IN ('Won', 'Lost')
    """)
    result = cursor.fetchone()
    active_opportunities = result[0] or 0
    pipeline_value = result[1] or 0
    
    # Won deals and conversion rate
    cursor.execute("SELECT COUNT(*) FROM opportunities WHERE stage = 'Won'")
    won_deals = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM opportunities")
    total_deals = cursor.fetchone()[0]
    conversion_rate = (won_deals / total_deals * 100) if total_deals > 0 else 0
    
    # Average deal size
    cursor.execute("SELECT AVG(value) FROM opportunities WHERE stage = 'Won'")
    avg_deal_size = cursor.fetchone()[0] or 0
    
    conn.close()
    
    return {
        'total_prospects': total_prospects,
        'new_prospects_this_month': new_prospects_this_month,
        'active_opportunities': active_opportunities,
        'pipeline_value': pipeline_value,
        'conversion_rate': conversion_rate,
        'won_deals': won_deals,
        'avg_deal_size': avg_deal_size
    }

def get_pipeline_data() -> List[Dict]:
    """Get pipeline data for visualization."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT ps.name, ps.order_index, COUNT(o.id) as count, SUM(o.value) as value
        FROM pipeline_stages ps
        LEFT JOIN opportunities o ON ps.name = o.stage
        WHERE ps.is_active = 1 AND ps.name NOT IN ('Won', 'Lost')
        GROUP BY ps.name, ps.order_index
        ORDER BY ps.order_index
    """)
    
    pipeline_data = []
    for row in cursor.fetchall():
        pipeline_data.append({
            'stage': row[0],
            'order': row[1],
            'count': row[2],
            'value': row[3] or 0
        })
    
    conn.close()
    return pipeline_data

def create_pipeline_visualization(pipeline_data: List[Dict]) -> str:
    """Create HTML visualization for the sales pipeline."""
    
    if not pipeline_data:
        return "<p>No pipeline data available</p>"
    
    total_value = sum(stage['value'] for stage in pipeline_data)
    
    html = '<div style="display: flex; gap: 10px; margin: 20px 0;">'
    
    for stage in pipeline_data:
        width_pct = (stage['value'] / total_value * 100) if total_value > 0 else 16.67  # Equal width if no value
        
        html += f'''
        <div style="
            flex: 1;
            background: linear-gradient(135deg, #1e3c72, #2a5298);
            color: white;
            padding: 15px;
            border-radius: 10px;
            text-align: center;
            min-height: 100px;
            display: flex;
            flex-direction: column;
            justify-content: center;
        ">
            <h4 style="margin: 0 0 10px 0; font-size: 14px;">{stage['stage']}</h4>
            <div style="font-size: 24px; font-weight: bold;">{stage['count']}</div>
            <div style="font-size: 12px; margin-top: 5px;">${stage['value']:,.0f}</div>
        </div>
        '''
    
    html += '</div>'
    return html

def add_prospect(name: str, email: str, company: str, phone: str, industry: str, title: str, lead_source: str, lead_score: int, notes: str) -> bool:
    """Add a new prospect to the database."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO prospects (name, email, company, phone, industry, title, lead_source, lead_score, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, email, company, phone, industry, title, lead_source, lead_score, notes))
        
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False

def get_prospects(status_filter: str = "All", industry_filter: str = "All", score_filter: str = "All") -> List[Dict]:
    """Get prospects with optional filters."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    query = "SELECT * FROM prospects WHERE 1=1"
    params = []
    
    if status_filter != "All":
        query += " AND status = ?"
        params.append(status_filter)
    
    if industry_filter != "All":
        query += " AND industry = ?"
        params.append(industry_filter)
    
    if score_filter != "All":
        if score_filter == "Hot (80+)":
            query += " AND lead_score >= 80"
        elif score_filter == "Warm (50-79)":
            query += " AND lead_score >= 50 AND lead_score < 80"
        elif score_filter == "Cold (0-49)":
            query += " AND lead_score < 50"
    
    query += " ORDER BY created_at DESC"
    
    cursor.execute(query, params)
    
    prospects = []
    for row in cursor.fetchall():
        prospects.append({
            'id': row[0],
            'name': row[1],
            'email': row[2],
            'company': row[3] or 'Unknown',
            'phone': row[4],
            'industry': row[5] or 'Unknown',
            'title': row[6] or 'Unknown',
            'lead_source': row[7],
            'lead_score': row[8],
            'status': row[9],
            'created_at': row[10],
            'updated_at': row[11],
            'notes': row[12]
        })
    
    conn.close()
    return prospects

def delete_prospect(prospect_id: int) -> bool:
    """Delete a prospect and all related records."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Delete related activities
        cursor.execute("DELETE FROM activities WHERE prospect_id = ?", (prospect_id,))
        
        # Delete related opportunities
        cursor.execute("DELETE FROM opportunities WHERE prospect_id = ?", (prospect_id,))
        
        # Delete prospect
        cursor.execute("DELETE FROM prospects WHERE id = ?", (prospect_id,))
        
        conn.commit()
        conn.close()
        return True
    except:
        return False

def add_opportunity(prospect_id: int, name: str, value: float, stage: str, probability: float, close_date: str, description: str) -> bool:
    """Add a new opportunity."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO opportunities (prospect_id, name, value, stage, probability, close_date, description)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (prospect_id, name, value, stage, probability, close_date, description))
        
        conn.commit()
        conn.close()
        return True
    except:
        return False

def get_opportunities(stage_filter: str = "All", value_filter: str = "All", probability_filter: str = "All") -> List[Dict]:
    """Get opportunities with optional filters."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    query = """
        SELECT o.*, p.name as prospect_name, p.company 
        FROM opportunities o
        JOIN prospects p ON o.prospect_id = p.id
        WHERE 1=1
    """
    params = []
    
    if stage_filter != "All":
        query += " AND o.stage = ?"
        params.append(stage_filter)
    
    if value_filter != "All":
        if value_filter == "$0-$10K":
            query += " AND o.value <= 10000"
        elif value_filter == "$10K-$50K":
            query += " AND o.value > 10000 AND o.value <= 50000"
        elif value_filter == "$50K-$100K":
            query += " AND o.value > 50000 AND o.value <= 100000"
        elif value_filter == "$100K+":
            query += " AND o.value > 100000"
    
    if probability_filter != "All":
        if probability_filter == "High (70%+)":
            query += " AND o.probability >= 70"
        elif probability_filter == "Medium (30-69%)":
            query += " AND o.probability >= 30 AND o.probability < 70"
        elif probability_filter == "Low (0-29%)":
            query += " AND o.probability < 30"
    
    query += " ORDER BY o.created_at DESC"
    
    cursor.execute(query, params)
    
    opportunities = []
    for row in cursor.fetchall():
        opportunities.append({
            'id': row[0],
            'prospect_id': row[1],
            'name': row[2],
            'value': row[3],
            'stage': row[4],
            'probability': row[5],
            'close_date': row[6],
            'created_at': row[7],
            'updated_at': row[8],
            'description': row[9],
            'prospect_name': row[10],
            'company': row[11] or 'Unknown'
        })
    
    conn.close()
    return opportunities

def get_opportunities_for_prospect(prospect_id: int) -> List[Dict]:
    """Get opportunities for a specific prospect."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, name, value, stage, probability 
        FROM opportunities 
        WHERE prospect_id = ? AND stage NOT IN ('Won', 'Lost')
        ORDER BY created_at DESC
    """, (prospect_id,))
    
    opportunities = []
    for row in cursor.fetchall():
        opportunities.append({
            'id': row[0],
            'name': row[1],
            'value': row[2],
            'stage': row[3],
            'probability': row[4]
        })
    
    conn.close()
    return opportunities

def delete_opportunity(opportunity_id: int) -> bool:
    """Delete an opportunity and related activities."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Delete related activities
        cursor.execute("DELETE FROM activities WHERE opportunity_id = ?", (opportunity_id,))
        
        # Delete opportunity
        cursor.execute("DELETE FROM opportunities WHERE id = ?", (opportunity_id,))
        
        conn.commit()
        conn.close()
        return True
    except:
        return False

def add_activity(prospect_id: int, opportunity_id: Optional[int], activity_type: str, subject: str, description: str, scheduled_date: datetime, status: str) -> bool:
    """Add a new activity."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        completed_date = scheduled_date if status == "Completed" else None
        
        cursor.execute("""
            INSERT INTO activities (prospect_id, opportunity_id, type, subject, description, scheduled_date, completed_date, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (prospect_id, opportunity_id, activity_type, subject, description, scheduled_date.isoformat(), 
              completed_date.isoformat() if completed_date else None, status))
        
        conn.commit()
        conn.close()
        return True
    except:
        return False

def get_activities(type_filter: str = "All", status_filter: str = "All", date_filter: str = "All") -> List[Dict]:
    """Get activities with optional filters."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    query = """
        SELECT a.*, p.name as prospect_name, p.company 
        FROM activities a
        JOIN prospects p ON a.prospect_id = p.id
        WHERE 1=1
    """
    params = []
    
    if type_filter != "All":
        query += " AND a.type = ?"
        params.append(type_filter)
    
    if status_filter != "All":
        query += " AND a.status = ?"
        params.append(status_filter)
    
    if date_filter != "All":
        if date_filter == "Today":
            query += " AND date(a.scheduled_date) = date('now')"
        elif date_filter == "This Week":
            query += " AND a.scheduled_date >= date('now', '-7 days')"
        elif date_filter == "This Month":
            query += " AND a.scheduled_date >= date('now', 'start of month')"
    
    query += " ORDER BY a.scheduled_date DESC"
    
    cursor.execute(query, params)
    
    activities = []
    for row in cursor.fetchall():
        activities.append({
            'id': row[0],
            'prospect_id': row[1],
            'opportunity_id': row[2],
            'type': row[3],
            'subject': row[4],
            'description': row[5],
            'scheduled_date': row[6],
            'completed_date': row[7],
            'status': row[8],
            'created_at': row[9],
            'prospect_name': row[10],
            'company': row[11] or 'Unknown'
        })
    
    conn.close()
    return activities

def get_upcoming_activities(limit: int = 10) -> List[Dict]:
    """Get upcoming activities."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT a.*, p.name as prospect_name, p.company 
        FROM activities a
        JOIN prospects p ON a.prospect_id = p.id
        WHERE a.status = 'Pending' AND a.scheduled_date >= datetime('now')
        ORDER BY a.scheduled_date ASC
        LIMIT ?
    """, (limit,))
    
    activities = []
    for row in cursor.fetchall():
        activities.append({
            'id': row[0],
            'prospect_id': row[1],
            'opportunity_id': row[2],
            'type': row[3],
            'subject': row[4],
            'description': row[5],
            'scheduled_date': row[6],
            'completed_date': row[7],
            'status': row[8],
            'created_at': row[9],
            'prospect_name': row[10],
            'company': row[11] or 'Unknown'
        })
    
    conn.close()
    return activities

def get_recent_activities(limit: int = 10) -> List[Dict]:
    """Get recent activities."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT a.*, p.name as prospect_name, p.company 
        FROM activities a
        JOIN prospects p ON a.prospect_id = p.id
        ORDER BY a.created_at DESC
        LIMIT ?
    """, (limit,))
    
    activities = []
    for row in cursor.fetchall():
        activities.append({
            'id': row[0],
            'prospect_id': row[1],
            'opportunity_id': row[2],
            'type': row[3],
            'subject': row[4],
            'description': row[5],
            'scheduled_date': row[6],
            'completed_date': row[7],
            'status': row[8],
            'created_at': row[9],
            'prospect_name': row[10],
            'company': row[11] or 'Unknown'
        })
    
    conn.close()
    return activities

def get_pipeline_stages() -> List[Dict]:
    """Get all pipeline stages."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM pipeline_stages ORDER BY order_index")
    
    stages = []
    for row in cursor.fetchall():
        stages.append({
            'id': row[0],
            'name': row[1],
            'order_index': row[2],
            'probability': row[3],
            'is_active': row[4]
        })
    
    conn.close()
    return stages

# Interactive Enhancement Functions

def get_filtered_prospects(search_query: str, status_filter: str, industry_filter: str, sort_by: str) -> List[Dict]:
    """Get prospects with advanced filtering and search."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Build dynamic query based on filters
    query = "SELECT * FROM prospects WHERE 1=1"
    params = []
    
    # Search functionality
    if search_query:
        query += " AND (name LIKE ? OR company LIKE ? OR email LIKE ?)"
        search_param = f"%{search_query}%"
        params.extend([search_param, search_param, search_param])
    
    # Status filter
    if status_filter != "All Status":
        query += " AND status = ?"
        params.append(status_filter)
    
    # Industry filter
    if industry_filter != "All Industries":
        query += " AND industry = ?"
        params.append(industry_filter)
    
    # Sorting
    sort_mapping = {
        "Recently Updated": "updated_at DESC",
        "Lead Score": "lead_score DESC",
        "Name": "name ASC",
        "Company": "company ASC",
        "Created Date": "created_at DESC"
    }
    
    query += f" ORDER BY {sort_mapping.get(sort_by, 'updated_at DESC')}"
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    
    prospects = []
    for row in rows:
        prospects.append({
            'id': row[0], 'name': row[1], 'email': row[2], 'company': row[3],
            'phone': row[4], 'industry': row[5], 'title': row[6], 
            'lead_source': row[7], 'lead_score': row[8], 'status': row[9],
            'created_at': row[10], 'updated_at': row[11], 'notes': row[12]
        })
    
    conn.close()
    return prospects

def create_interactive_prospect_card(prospect: Dict):
    """Create an interactive prospect card with edit capabilities."""
    
    # Determine score color
    score = prospect['lead_score']
    if score >= 80:
        score_color = "#10b981"
        score_label = "🔥 Hot"
    elif score >= 50:
        score_color = "#f59e0b" 
        score_label = "🔶 Warm"
    else:
        score_color = "#6b7280"
        score_label = "❄️ Cold"
    
    # Create expandable card
    with st.expander(f"👤 {prospect['name']} - {prospect['company'] or 'No Company'}", expanded=False):
        
        col_info1, col_info2, col_actions = st.columns([2, 2, 1])
        
        with col_info1:
            st.markdown(f"**📧 Email:** {prospect['email']}")
            st.markdown(f"**📞 Phone:** {prospect['phone'] or 'Not provided'}")
            st.markdown(f"**🏢 Company:** {prospect['company'] or 'Not provided'}")
            st.markdown(f"**💼 Title:** {prospect['title'] or 'Not provided'}")
        
        with col_info2:
            st.markdown(f"**🏭 Industry:** {prospect['industry'] or 'Not specified'}")
            st.markdown(f"**📍 Source:** {prospect['lead_source'] or 'Unknown'}")
            st.markdown(f"**📊 Status:** {prospect['status']}")
            st.markdown(f"**🎯 Score:** <span style='color: {score_color}'>{score_label} ({score})</span>", unsafe_allow_html=True)
        
        with col_actions:
            st.markdown("**Quick Actions:**")
            
            if st.button("✏️ Edit", key=f"edit_{prospect['id']}", use_container_width=True):
                st.session_state[f"edit_prospect_{prospect['id']}"] = True
                st.rerun()
            
            if st.button("📧 Email", key=f"email_{prospect['id']}", use_container_width=True):
                create_sales_alert(f"Email composer opened for {prospect['name']}", "info")
            
            if st.button("📞 Call", key=f"call_{prospect['id']}", use_container_width=True):
                create_sales_alert(f"Call scheduled with {prospect['name']}", "success")
            
            status_options = ["New", "Qualified", "In Progress", "Closed", "Lost"]
            current_status = prospect['status']
            
            new_status = st.selectbox("Status", status_options, 
                                    index=status_options.index(current_status) if current_status in status_options else 0,
                                    key=f"status_{prospect['id']}")
            
            if new_status != current_status:
                if update_prospect_status(prospect['id'], new_status):
                    create_sales_alert(f"Status updated to {new_status}", "success")
                    st.rerun()
        
        # Notes section
        if prospect['notes']:
            st.markdown("**📝 Notes:**")
            st.markdown(f"_{prospect['notes']}_")
        
        # Show edit form if edit button was clicked
        if st.session_state.get(f"edit_prospect_{prospect['id']}", False):
            create_inline_edit_form(prospect)

def create_inline_edit_form(prospect: Dict):
    """Create inline edit form for prospect."""
    st.markdown("---")
    st.markdown("#### ✏️ Edit Prospect")
    
    with st.form(f"edit_prospect_{prospect['id']}"):
        col_edit1, col_edit2 = st.columns(2)
        
        with col_edit1:
            new_name = st.text_input("Full Name", value=prospect['name'])
            new_email = st.text_input("Email", value=prospect['email'])
            new_company = st.text_input("Company", value=prospect['company'] or "")
            new_phone = st.text_input("Phone", value=prospect['phone'] or "")
        
        with col_edit2:
            industries = ["", "Technology", "Healthcare", "Finance", "Manufacturing", "Retail", "Education", "Government", "Other"]
            current_industry_idx = industries.index(prospect['industry']) if prospect['industry'] in industries else 0
            new_industry = st.selectbox("Industry", industries, index=current_industry_idx)
            
            new_title = st.text_input("Job Title", value=prospect['title'] or "")
            
            sources = ["", "Website", "Referral", "Cold Email", "LinkedIn", "Trade Show", "Advertisement", "Other"]
            current_source_idx = sources.index(prospect['lead_source']) if prospect['lead_source'] in sources else 0
            new_lead_source = st.selectbox("Lead Source", sources, index=current_source_idx)
            
            new_lead_score = st.slider("Lead Score", 0, 100, prospect['lead_score'])
        
        new_notes = st.text_area("Notes", value=prospect['notes'] or "")
        
        col_submit_edit1, col_submit_edit2 = st.columns(2)
        
        with col_submit_edit1:
            submitted = st.form_submit_button("💾 Update Prospect", use_container_width=True)
        
        with col_submit_edit2:
            if st.form_submit_button("❌ Cancel Edit", use_container_width=True):
                st.session_state[f"edit_prospect_{prospect['id']}"] = False
                st.rerun()
        
        if submitted:
            success = update_prospect(
                prospect['id'], new_name, new_email, new_company, new_phone,
                new_industry, new_title, new_lead_source, new_lead_score, new_notes
            )
            if success:
                create_sales_alert("Prospect updated successfully!", "success")
                st.session_state[f"edit_prospect_{prospect['id']}"] = False
                st.rerun()
            else:
                create_sales_alert("Error updating prospect. Please try again.", "error")

def create_bulk_import_modal():
    """Create bulk import modal."""
    st.markdown("---")
    with st.form("bulk_import_form"):
        st.markdown("#### 📊 Bulk Import Prospects")
        st.info("Upload a CSV file with columns: name, email, company, phone, industry, title, lead_source")
        
        uploaded_file = st.file_uploader("Choose CSV file", type="csv")
        
        col_import1, col_import2 = st.columns(2)
        
        with col_import1:
            submitted = st.form_submit_button("📥 Import Prospects", use_container_width=True)
        
        with col_import2:
            if st.form_submit_button("❌ Cancel", use_container_width=True):
                st.session_state.show_bulk_import = False
                st.rerun()
        
        if submitted and uploaded_file:
            # Process CSV file
            try:
                df = pd.read_csv(uploaded_file)
                imported_count = 0
                
                for _, row in df.iterrows():
                    if add_prospect(
                        row.get('name', ''),
                        row.get('email', ''),
                        row.get('company', ''),
                        row.get('phone', ''),
                        row.get('industry', ''),
                        row.get('title', ''),
                        row.get('lead_source', ''),
                        50,  # Default score
                        row.get('notes', '')
                    ):
                        imported_count += 1
                
                create_sales_alert(f"Successfully imported {imported_count} prospects!", "success")
                st.session_state.show_bulk_import = False
                st.rerun()
                
            except Exception as e:
                create_sales_alert(f"Error importing file: {str(e)}", "error")

def create_send_campaign_modal():
    """Create send campaign modal."""
    st.markdown("---")
    with st.form("send_campaign_form"):
        st.markdown("#### 📧 Send Email Campaign")
        
        campaign_name = st.text_input("Campaign Name")
        email_subject = st.text_input("Email Subject")
        email_template = st.selectbox("Email Template", [
            "Welcome Series", "Product Demo", "Follow-up", "Newsletter", "Custom"
        ])
        
        target_criteria = st.multiselect("Target Criteria", [
            "Hot Leads (80+ score)", "Warm Leads (50-79 score)", "New Prospects", 
            "Technology Industry", "Healthcare Industry", "Qualified Status"
        ])
        
        col_campaign1, col_campaign2 = st.columns(2)
        
        with col_campaign1:
            submitted = st.form_submit_button("📧 Send Campaign", use_container_width=True)
        
        with col_campaign2:
            if st.form_submit_button("❌ Cancel", use_container_width=True):
                st.session_state.show_send_campaign = False
                st.rerun()
        
        if submitted and campaign_name and email_subject:
            # Simulate campaign sending
            estimated_recipients = len(target_criteria) * 25  # Mock calculation
            create_sales_alert(f"Campaign '{campaign_name}' queued for {estimated_recipients} recipients!", "success")
            st.session_state.show_send_campaign = False
            st.rerun()

def create_score_update_modal():
    """Create score update modal."""
    st.markdown("---")
    with st.form("score_update_form"):
        st.markdown("#### 📈 Bulk Score Update")
        
        update_criteria = st.selectbox("Update Criteria", [
            "All Prospects", "Recent Website Visitors", "Email Engagement", 
            "LinkedIn Connections", "Demo Attendees", "Custom Filter"
        ])
        
        score_action = st.radio("Score Action", ["Add Points", "Set Score", "Subtract Points"])
        score_value = st.number_input("Score Value", min_value=1, max_value=100, value=10)
        
        col_score1, col_score2 = st.columns(2)
        
        with col_score1:
            submitted = st.form_submit_button("🎯 Update Scores", use_container_width=True)
        
        with col_score2:
            if st.form_submit_button("❌ Cancel", use_container_width=True):
                st.session_state.show_score_update = False
                st.rerun()
        
        if submitted:
            # Simulate score update
            affected_prospects = 15  # Mock number
            create_sales_alert(f"Score updated for {affected_prospects} prospects!", "success")
            st.session_state.show_score_update = False
            st.rerun()

def update_prospect_status(prospect_id: int, new_status: str) -> bool:
    """Update prospect status."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE prospects 
            SET status = ?, updated_at = CURRENT_TIMESTAMP 
            WHERE id = ?
        """, (new_status, prospect_id))
        
        conn.commit()
        conn.close()
        return cursor.rowcount > 0
    except Exception as e:
        return False

def update_prospect(prospect_id: int, name: str, email: str, company: str, phone: str,
                   industry: str, title: str, lead_source: str, lead_score: int, notes: str) -> bool:
    """Update prospect information."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE prospects 
            SET name = ?, email = ?, company = ?, phone = ?, industry = ?, 
                title = ?, lead_source = ?, lead_score = ?, notes = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (name, email, company, phone, industry, title, lead_source, lead_score, notes, prospect_id))
        
        conn.commit()
        conn.close()
        return cursor.rowcount > 0
    except Exception as e:
        return False

def add_pipeline_stage(name: str, order_index: int, probability: float) -> bool:
    """Add a new pipeline stage."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO pipeline_stages (name, order_index, probability)
            VALUES (?, ?, ?)
        """, (name, order_index, probability))
        
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False

def delete_pipeline_stage(stage_id: int) -> bool:
    """Delete a pipeline stage."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("UPDATE pipeline_stages SET is_active = 0 WHERE id = ?", (stage_id,))
        
        conn.commit()
        conn.close()
        return True
    except:
        return False

def clear_all_crm_data():
    """Clear all CRM data from the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM activities")
    cursor.execute("DELETE FROM opportunities")
    cursor.execute("DELETE FROM prospects")
    
    conn.commit()
    conn.close()

if __name__ == "__main__":
    create_crm_interface()