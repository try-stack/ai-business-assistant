"""
B2B Email Campaign Management module.
Create, manage, and track email campaigns for lead nurturing and sales automation.
"""

import streamlit as st
import json
import sqlite3
from datetime import datetime, timedelta, date
from typing import Dict, List, Optional
import pandas as pd
import numpy as np
try:
    import plotly.express as px
    import plotly.graph_objects as go
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False
from b2b_styles import (
    load_b2b_sales_css, create_b2b_header, create_sales_metric_card,
    create_sales_alert
)

# Database setup for email campaigns
DB_PATH = "b2b_crm.db"

def init_email_campaign_database():
    """Initialize email campaign database tables."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Email campaigns table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS email_campaigns (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        subject TEXT NOT NULL,
        content TEXT NOT NULL,
        campaign_type TEXT DEFAULT 'manual',
        status TEXT DEFAULT 'draft',
        target_audience TEXT,
        scheduled_date TIMESTAMP,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        sent_count INTEGER DEFAULT 0,
        open_rate REAL DEFAULT 0.0,
        click_rate REAL DEFAULT 0.0,
        response_rate REAL DEFAULT 0.0
    )
    ''')
    
    # Email templates table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS email_templates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        category TEXT DEFAULT 'general',
        subject_template TEXT NOT NULL,
        content_template TEXT NOT NULL,
        variables TEXT,
        usage_count INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Campaign recipients table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS campaign_recipients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        campaign_id INTEGER,
        prospect_id INTEGER,
        email_address TEXT NOT NULL,
        status TEXT DEFAULT 'pending',
        sent_at TIMESTAMP,
        opened_at TIMESTAMP,
        clicked_at TIMESTAMP,
        responded_at TIMESTAMP,
        bounce_reason TEXT,
        FOREIGN KEY (campaign_id) REFERENCES email_campaigns (id),
        FOREIGN KEY (prospect_id) REFERENCES prospects (id)
    )
    ''')
    
    # Email sequences table (for drip campaigns)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS email_sequences (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT,
        trigger_event TEXT DEFAULT 'manual',
        is_active BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Sequence steps table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS sequence_steps (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sequence_id INTEGER,
        step_number INTEGER,
        template_id INTEGER,
        delay_days INTEGER DEFAULT 0,
        delay_hours INTEGER DEFAULT 0,
        send_condition TEXT,
        is_active BOOLEAN DEFAULT 1,
        FOREIGN KEY (sequence_id) REFERENCES email_sequences (id),
        FOREIGN KEY (template_id) REFERENCES email_templates (id)
    )
    ''')
    
    conn.commit()
    conn.close()
    
    # Insert default templates if not exists
    insert_default_email_templates()

def insert_default_email_templates():
    """Insert default email templates."""
    default_templates = [
        {
            'name': 'Welcome Email',
            'category': 'onboarding',
            'subject': 'Welcome to {company_name}, {first_name}!',
            'content': '''Hi {first_name},

Welcome to {company_name}! We're excited to help you achieve {primary_goal}.

Next steps:
1. Schedule a discovery call
2. Review our solutions
3. Create a customized proposal

Best regards,
{sender_name}''',
            'variables': '["first_name", "company_name", "primary_goal", "sender_name"]'
        },
        {
            'name': 'Cold Outreach',
            'category': 'prospecting',
            'subject': 'Quick question about {company_name}\'s {business_area}',
            'content': '''Hi {first_name},

I noticed {company_name} is working on {business_area}. Many companies in {industry} are facing challenges with {common_challenge}.

We've helped similar organizations achieve {benefit_1} and {benefit_2}.

Would you be open to a brief 15-minute conversation about how this might apply to {company_name}?

Best regards,
{sender_name}''',
            'variables': '["first_name", "company_name", "business_area", "industry", "common_challenge", "benefit_1", "benefit_2", "sender_name"]'
        },
        {
            'name': 'Follow-up After Demo',
            'category': 'follow_up',
            'subject': 'Thanks for your time today, {first_name}',
            'content': '''Hi {first_name},

Thank you for taking the time to meet with me today. I enjoyed learning about {company_name}'s goals around {discussed_topic}.

As promised, I'm attaching:
- Product overview document
- ROI calculator
- Case study from {similar_company}

Based on our conversation, I believe we can help you achieve {specific_outcome}.

Would you like to schedule a follow-up call to discuss next steps?

Best regards,
{sender_name}''',
            'variables': '["first_name", "company_name", "discussed_topic", "similar_company", "specific_outcome", "sender_name"]'
        },
        {
            'name': 'Proposal Follow-up',
            'category': 'closing',
            'subject': 'Following up on our proposal for {company_name}',
            'content': '''Hi {first_name},

I wanted to follow up on the proposal I sent for {company_name} last week.

Key highlights:
- {key_benefit_1}
- {key_benefit_2} 
- {roi_projection}% ROI in {payback_period}

Do you have any questions about the proposal? I'm happy to schedule a call to discuss any concerns or modifications.

What's the best next step from your perspective?

Best regards,
{sender_name}''',
            'variables': '["first_name", "company_name", "key_benefit_1", "key_benefit_2", "roi_projection", "payback_period", "sender_name"]'
        }
    ]
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    for template in default_templates:
        cursor.execute("""
            INSERT OR IGNORE INTO email_templates (name, category, subject_template, content_template, variables)
            VALUES (?, ?, ?, ?, ?)
        """, (
            template['name'], template['category'], template['subject'], 
            template['content'], template['variables']
        ))
    
    conn.commit()
    conn.close()

def create_email_campaign_interface():
    """Create the email campaign management interface."""
    
    load_b2b_sales_css()
    init_email_campaign_database()
    
    create_b2b_header("Email Campaign Manager", "Create, manage, and track email campaigns for sales automation")
    
    # Main navigation tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📧 Campaigns", "📝 Templates", "🔄 Sequences", "📊 Analytics", "⚙️ Settings"
    ])
    
    with tab1:
        create_campaigns_tab()
    
    with tab2:
        create_templates_tab()
    
    with tab3:
        create_sequences_tab()
    
    with tab4:
        create_email_analytics_tab()
    
    with tab5:
        create_email_settings_tab()

def create_campaigns_tab():
    """Create the campaigns management tab."""
    
    st.markdown("### 📧 Email Campaigns")
    
    # Campaign overview metrics
    campaign_stats = get_campaign_statistics()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        create_sales_metric_card(
            "Active Campaigns",
            str(campaign_stats['active_campaigns']),
            f"{campaign_stats['scheduled_campaigns']} scheduled",
            "positive"
        )
    
    with col2:
        create_sales_metric_card(
            "Total Sent",
            f"{campaign_stats['total_sent']:,}",
            "This month",
            "positive"
        )
    
    with col3:
        create_sales_metric_card(
            "Avg Open Rate",
            f"{campaign_stats['avg_open_rate']:.1f}%",
            f"Industry avg: 22%",
            "positive" if campaign_stats['avg_open_rate'] > 22 else "warning"
        )
    
    with col4:
        create_sales_metric_card(
            "Response Rate",
            f"{campaign_stats['response_rate']:.1f}%",
            f"Target: 5%",
            "positive" if campaign_stats['response_rate'] >= 5 else "warning"
        )
    
    # Action buttons
    st.markdown("---")
    col_action1, col_action2, col_action3 = st.columns([1, 1, 2])
    
    with col_action1:
        if st.button("➕ Create Campaign", use_container_width=True):
            st.session_state.show_create_campaign = True
    
    with col_action2:
        if st.button("📊 Campaign Analytics", use_container_width=True):
            st.session_state.show_analytics = True
    
    # Create campaign form
    if st.session_state.get("show_create_campaign", False):
        create_campaign_form()
    
    # Campaign list
    st.markdown("---")
    st.markdown("#### 📋 Current Campaigns")
    
    campaigns = get_email_campaigns()
    
    if campaigns:
        for campaign in campaigns:
            with st.expander(f"📧 {campaign['name']} ({campaign['status'].title()})", expanded=False):
                
                col_camp1, col_camp2 = st.columns([2, 1])
                
                with col_camp1:
                    st.markdown(f"**Subject:** {campaign['subject']}")
                    st.markdown(f"**Type:** {campaign['campaign_type'].replace('_', ' ').title()}")
                    st.markdown(f"**Target Audience:** {campaign['target_audience'] or 'All prospects'}")
                    
                    if campaign['scheduled_date']:
                        scheduled_dt = datetime.fromisoformat(campaign['scheduled_date'])
                        st.markdown(f"**Scheduled:** {scheduled_dt.strftime('%m/%d/%Y %H:%M')}")
                    
                    # Campaign content preview
                    with st.expander("📝 Content Preview", expanded=False):
                        st.markdown("**Email Content:**")
                        st.text_area("", value=campaign['content'][:500] + "..." if len(campaign['content']) > 500 else campaign['content'], height=100, disabled=True, key=f"content_preview_{campaign['id']}")
                
                with col_camp2:
                    if campaign['status'] == 'sent':
                        st.markdown("**📊 Performance:**")
                        st.markdown(f"• Sent: {campaign['sent_count']}")
                        st.markdown(f"• Open Rate: {campaign['open_rate']:.1f}%")
                        st.markdown(f"• Click Rate: {campaign['click_rate']:.1f}%")
                        st.markdown(f"• Response Rate: {campaign['response_rate']:.1f}%")
                    
                    st.markdown("**Actions:**")
                    
                    if campaign['status'] == 'draft':
                        if st.button(f"🚀 Send Now", key=f"send_{campaign['id']}"):
                            send_campaign(campaign['id'])
                            create_sales_alert(f"Campaign '{campaign['name']}' sent successfully!", "success")
                            st.rerun()
                        
                        if st.button(f"📅 Schedule", key=f"schedule_{campaign['id']}"):
                            st.session_state.schedule_campaign_id = campaign['id']
                    
                    elif campaign['status'] == 'scheduled':
                        if st.button(f"⏹️ Cancel", key=f"cancel_{campaign['id']}"):
                            cancel_campaign(campaign['id'])
                            create_sales_alert(f"Campaign '{campaign['name']}' cancelled", "warning")
                            st.rerun()
                    
                    if st.button(f"📊 View Details", key=f"details_{campaign['id']}"):
                        st.session_state.view_campaign_id = campaign['id']
                    
                    if st.button(f"✏️ Edit", key=f"edit_{campaign['id']}"):
                        st.session_state.edit_campaign_id = campaign['id']
                    
                    if st.button(f"🗑️ Delete", key=f"delete_{campaign['id']}"):
                        if delete_campaign(campaign['id']):
                            create_sales_alert(f"Campaign '{campaign['name']}' deleted", "success")
                            st.rerun()
    else:
        st.info("No campaigns created yet. Create your first campaign to get started!")
    
    # Campaign scheduling modal
    if st.session_state.get("schedule_campaign_id"):
        show_campaign_scheduler(st.session_state.schedule_campaign_id)
    
    # Campaign details modal
    if st.session_state.get("view_campaign_id"):
        show_campaign_details(st.session_state.view_campaign_id)

def create_campaign_form():
    """Create the campaign creation form."""
    
    st.markdown("---")
    st.markdown("#### ➕ Create New Campaign")
    
    with st.form("create_campaign_form"):
        
        col_form1, col_form2 = st.columns(2)
        
        with col_form1:
            campaign_name = st.text_input("Campaign Name*", placeholder="October Product Launch")
            campaign_type = st.selectbox("Campaign Type", [
                "manual", "automated", "drip_sequence", "follow_up", "announcement"
            ])
            
            # Get templates for dropdown
            templates = get_email_templates()
            template_options = {f"{t['name']} ({t['category']})": t['id'] for t in templates}
            
            selected_template = st.selectbox("Email Template (Optional)", ["Create from scratch"] + list(template_options.keys()))
        
        with col_form2:
            target_audience = st.selectbox("Target Audience", [
                "All Prospects", "Hot Leads", "Warm Leads", "Cold Leads", 
                "Qualified Prospects", "Custom Segment"
            ])
            
            send_option = st.radio("Send Option", ["Send Now", "Schedule Later", "Save as Draft"])
            
            if send_option == "Schedule Later":
                scheduled_date = st.datetime_input(
                    "Schedule Date/Time",
                    value=datetime.now() + timedelta(hours=1),
                    min_value=datetime.now()
                )
        
        # Email content
        st.markdown("**Email Content:**")
        
        if selected_template != "Create from scratch" and selected_template in template_options:
            template_id = template_options[selected_template]
            template_data = get_email_template(template_id)
            default_subject = template_data['subject_template']
            default_content = template_data['content_template']
        else:
            default_subject = ""
            default_content = ""
        
        email_subject = st.text_input("Subject Line*", value=default_subject, placeholder="Your subject line here...")
        email_content = st.text_area(
            "Email Content*", 
            value=default_content,
            height=300,
            placeholder="Write your email content here...\n\nYou can use variables like {first_name}, {company_name}, etc."
        )
        
        # Variables helper
        with st.expander("📝 Available Variables", expanded=False):
            st.markdown("""
            You can use these variables in your email content:
            - `{first_name}` - Prospect's first name
            - `{last_name}` - Prospect's last name  
            - `{company_name}` - Prospect's company
            - `{industry}` - Prospect's industry
            - `{title}` - Prospect's job title
            - `{sender_name}` - Your name
            - `{sender_title}` - Your title
            - `{sender_company}` - Your company
            """)
        
        # Form submission
        col_submit1, col_submit2 = st.columns([1, 3])
        
        with col_submit1:
            submitted = st.form_submit_button("💾 Create Campaign", use_container_width=True)
        
        with col_submit2:
            if st.form_submit_button("❌ Cancel", use_container_width=True):
                st.session_state.show_create_campaign = False
                st.rerun()
        
        if submitted:
            if campaign_name and email_subject and email_content:
                
                # Determine campaign status based on send option
                if send_option == "Send Now":
                    status = "sent"
                    scheduled_dt = None
                elif send_option == "Schedule Later":
                    status = "scheduled" 
                    scheduled_dt = scheduled_date
                else:
                    status = "draft"
                    scheduled_dt = None
                
                success = create_email_campaign(
                    campaign_name, email_subject, email_content, campaign_type,
                    status, target_audience, scheduled_dt
                )
                
                if success:
                    if send_option == "Send Now":
                        create_sales_alert(f"Campaign '{campaign_name}' created and sent!", "success")
                    elif send_option == "Schedule Later":
                        create_sales_alert(f"Campaign '{campaign_name}' scheduled for {scheduled_date.strftime('%m/%d/%Y %H:%M')}!", "success")
                    else:
                        create_sales_alert(f"Campaign '{campaign_name}' saved as draft!", "success")
                    
                    st.session_state.show_create_campaign = False
                    st.rerun()
                else:
                    create_sales_alert("Error creating campaign. Please try again.", "error")
            else:
                create_sales_alert("Please fill in all required fields.", "warning")

def create_templates_tab():
    """Create the email templates tab."""
    
    st.markdown("### 📝 Email Templates")
    
    # Template metrics
    template_stats = get_template_statistics()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        create_sales_metric_card(
            "Total Templates",
            str(template_stats['total_templates']),
            f"{template_stats['custom_templates']} custom",
            "positive"
        )
    
    with col2:
        create_sales_metric_card(
            "Most Used",
            template_stats['most_used_template'],
            f"{template_stats['most_used_count']} times",
            "positive"
        )
    
    with col3:
        create_sales_metric_card(
            "Categories",
            str(template_stats['categories']),
            "Different types",
            "positive"
        )
    
    # Action buttons
    col_temp_action1, col_temp_action2 = st.columns([1, 3])
    
    with col_temp_action1:
        if st.button("➕ Create Template", use_container_width=True):
            st.session_state.show_create_template = True
    
    # Create template form
    if st.session_state.get("show_create_template", False):
        create_template_form()
    
    # Template list by category
    st.markdown("---")
    templates = get_email_templates()
    
    if templates:
        categories = list(set([t['category'] for t in templates]))
        
        for category in categories:
            st.markdown(f"#### 📁 {category.replace('_', ' ').title()} Templates")
            
            category_templates = [t for t in templates if t['category'] == category]
            
            for template in category_templates:
                with st.expander(f"📝 {template['name']}", expanded=False):
                    
                    col_temp1, col_temp2 = st.columns([2, 1])
                    
                    with col_temp1:
                        st.markdown(f"**Subject:** {template['subject_template']}")
                        st.markdown("**Content Preview:**")
                        st.text_area(
                            "", 
                            value=template['content_template'][:300] + "..." if len(template['content_template']) > 300 else template['content_template'],
                            height=150, 
                            disabled=True, 
                            key=f"template_preview_{template['id']}"
                        )
                    
                    with col_temp2:
                        st.markdown(f"**Usage Count:** {template['usage_count']}")
                        
                        if template.get('variables'):
                            variables = json.loads(template['variables'])
                            st.markdown("**Variables:**")
                            for var in variables:
                                st.markdown(f"• `{{{var}}}`")
                        
                        st.markdown("**Actions:**")
                        
                        if st.button(f"📧 Use in Campaign", key=f"use_template_{template['id']}"):
                            st.session_state.selected_template_id = template['id']
                            st.session_state.show_create_campaign = True
                            st.rerun()
                        
                        if st.button(f"✏️ Edit", key=f"edit_template_{template['id']}"):
                            st.session_state.edit_template_id = template['id']
                        
                        if st.button(f"📋 Duplicate", key=f"duplicate_template_{template['id']}"):
                            if duplicate_template(template['id']):
                                create_sales_alert(f"Template '{template['name']}' duplicated!", "success")
                                st.rerun()
                        
                        if st.button(f"🗑️ Delete", key=f"delete_template_{template['id']}"):
                            if delete_template(template['id']):
                                create_sales_alert(f"Template '{template['name']}' deleted!", "success")
                                st.rerun()
    else:
        st.info("No templates available. Create your first template to get started!")

def create_template_form():
    """Create the template creation form."""
    
    st.markdown("---")
    st.markdown("#### ➕ Create New Template")
    
    with st.form("create_template_form"):
        
        col_temp_form1, col_temp_form2 = st.columns(2)
        
        with col_temp_form1:
            template_name = st.text_input("Template Name*", placeholder="Welcome Email")
            template_category = st.selectbox("Category", [
                "prospecting", "follow_up", "onboarding", "closing", 
                "announcement", "nurturing", "thank_you", "other"
            ])
        
        with col_temp_form2:
            # Variables input
            variables_input = st.text_input(
                "Variables (comma-separated)", 
                placeholder="first_name, company_name, sender_name",
                help="Enter variable names that can be used in the template"
            )
        
        template_subject = st.text_input("Subject Template*", placeholder="Welcome to our platform, {first_name}!")
        
        template_content = st.text_area(
            "Content Template*",
            height=250,
            placeholder="Hi {first_name},\n\nWelcome to our platform...",
            help="Use {variable_name} to insert dynamic content"
        )
        
        # Form submission
        col_temp_submit1, col_temp_submit2 = st.columns([1, 3])
        
        with col_temp_submit1:
            temp_submitted = st.form_submit_button("💾 Create Template", use_container_width=True)
        
        with col_temp_submit2:
            if st.form_submit_button("❌ Cancel", use_container_width=True):
                st.session_state.show_create_template = False
                st.rerun()
        
        if temp_submitted:
            if template_name and template_subject and template_content:
                
                # Process variables
                variables_list = []
                if variables_input:
                    variables_list = [v.strip() for v in variables_input.split(',')]
                
                success = create_email_template(
                    template_name, template_category, template_subject, 
                    template_content, variables_list
                )
                
                if success:
                    create_sales_alert(f"Template '{template_name}' created successfully!", "success")
                    st.session_state.show_create_template = False
                    st.rerun()
                else:
                    create_sales_alert("Error creating template. Please try again.", "error")
            else:
                create_sales_alert("Please fill in all required fields.", "warning")

def create_sequences_tab():
    """Create the email sequences (drip campaigns) tab."""
    
    st.markdown("### 🔄 Email Sequences (Drip Campaigns)")
    
    st.info("📧 **Email Sequences** allow you to create automated drip campaigns that send a series of emails over time based on triggers and conditions.")
    
    # Sequence metrics
    sequence_stats = get_sequence_statistics()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        create_sales_metric_card(
            "Active Sequences",
            str(sequence_stats['active_sequences']),
            f"{sequence_stats['total_sequences']} total",
            "positive"
        )
    
    with col2:
        create_sales_metric_card(
            "Enrolled Prospects",
            str(sequence_stats['enrolled_prospects']),
            "Currently active",
            "positive"
        )
    
    with col3:
        create_sales_metric_card(
            "Completion Rate",
            f"{sequence_stats['completion_rate']:.1f}%",
            "Average across sequences",
            "positive"
        )
    
    # Action buttons
    if st.button("➕ Create Sequence"):
        st.session_state.show_create_sequence = True
    
    # Create sequence form
    if st.session_state.get("show_create_sequence", False):
        create_sequence_form()
    
    # Sequence list
    st.markdown("---")
    st.markdown("#### 📋 Email Sequences")
    
    sequences = get_email_sequences()
    
    if sequences:
        for sequence in sequences:
            with st.expander(f"🔄 {sequence['name']} ({'Active' if sequence['is_active'] else 'Inactive'})", expanded=False):
                
                col_seq1, col_seq2 = st.columns([2, 1])
                
                with col_seq1:
                    st.markdown(f"**Description:** {sequence['description'] or 'No description'}")
                    st.markdown(f"**Trigger:** {sequence['trigger_event'].replace('_', ' ').title()}")
                    
                    # Show sequence steps
                    steps = get_sequence_steps(sequence['id'])
                    if steps:
                        st.markdown("**Sequence Steps:**")
                        for i, step in enumerate(steps, 1):
                            delay_text = f"{step['delay_days']} days" if step['delay_days'] > 0 else "Immediate"
                            if step['delay_hours'] > 0:
                                delay_text += f", {step['delay_hours']} hours"
                            
                            template_name = get_template_name(step['template_id']) 
                            st.markdown(f"  {i}. **{template_name}** - Send after {delay_text}")
                
                with col_seq2:
                    st.markdown("**Actions:**")
                    
                    if sequence['is_active']:
                        if st.button(f"⏸️ Pause", key=f"pause_seq_{sequence['id']}"):
                            toggle_sequence_status(sequence['id'], False)
                            create_sales_alert(f"Sequence '{sequence['name']}' paused", "warning")
                            st.rerun()
                    else:
                        if st.button(f"▶️ Activate", key=f"activate_seq_{sequence['id']}"):
                            toggle_sequence_status(sequence['id'], True)
                            create_sales_alert(f"Sequence '{sequence['name']}' activated", "success")
                            st.rerun()
                    
                    if st.button(f"👥 View Enrolled", key=f"enrolled_seq_{sequence['id']}"):
                        st.session_state.view_sequence_id = sequence['id']
                    
                    if st.button(f"✏️ Edit", key=f"edit_seq_{sequence['id']}"):
                        st.session_state.edit_sequence_id = sequence['id']
                    
                    if st.button(f"🗑️ Delete", key=f"delete_seq_{sequence['id']}"):
                        if delete_sequence(sequence['id']):
                            create_sales_alert(f"Sequence '{sequence['name']}' deleted", "success")
                            st.rerun()
    else:
        st.info("No email sequences created yet. Create your first drip campaign to get started!")

def create_sequence_form():
    """Create the email sequence creation form."""
    
    st.markdown("---")
    st.markdown("#### ➕ Create Email Sequence")
    
    with st.form("create_sequence_form"):
        
        sequence_name = st.text_input("Sequence Name*", placeholder="New Lead Nurturing Sequence")
        sequence_description = st.text_area("Description", placeholder="Describe what this sequence does...")
        
        trigger_event = st.selectbox("Trigger Event", [
            "manual", "new_prospect", "demo_completed", "proposal_sent", 
            "no_response", "lead_score_change", "website_visit"
        ])
        
        st.markdown("**Sequence Steps:**")
        st.info("Add the emails that will be sent in this sequence. Each step can have a delay before sending.")
        
        # Dynamic step creation
        if "sequence_steps" not in st.session_state:
            st.session_state.sequence_steps = [{"template_id": None, "delay_days": 0, "delay_hours": 0}]
        
        templates = get_email_templates()
        template_options = {f"{t['name']} ({t['category']})": t['id'] for t in templates}
        
        for i, step in enumerate(st.session_state.sequence_steps):
            st.markdown(f"**Step {i + 1}:**")
            
            col_step1, col_step2, col_step3, col_step4 = st.columns([3, 1, 1, 1])
            
            with col_step1:
                selected_template = st.selectbox(
                    f"Email Template", 
                    list(template_options.keys()),
                    key=f"template_step_{i}"
                )
                step["template_id"] = template_options[selected_template]
            
            with col_step2:
                step["delay_days"] = st.number_input(
                    f"Delay (Days)", 
                    min_value=0, 
                    value=step["delay_days"],
                    key=f"delay_days_{i}"
                )
            
            with col_step3:
                step["delay_hours"] = st.number_input(
                    f"Delay (Hours)", 
                    min_value=0, 
                    max_value=23,
                    value=step["delay_hours"],
                    key=f"delay_hours_{i}"
                )
            
            with col_step4:
                if len(st.session_state.sequence_steps) > 1:
                    if st.button(f"🗑️", key=f"remove_step_{i}", help="Remove step"):
                        st.session_state.sequence_steps.pop(i)
                        st.rerun()
        
        # Add/remove step buttons
        col_step_btn1, col_step_btn2 = st.columns([1, 3])
        
        with col_step_btn1:
            if st.button("➕ Add Step"):
                st.session_state.sequence_steps.append({"template_id": None, "delay_days": 1, "delay_hours": 0})
                st.rerun()
        
        # Form submission
        col_seq_submit1, col_seq_submit2 = st.columns([1, 3])
        
        with col_seq_submit1:
            seq_submitted = st.form_submit_button("💾 Create Sequence", use_container_width=True)
        
        with col_seq_submit2:
            if st.form_submit_button("❌ Cancel", use_container_width=True):
                st.session_state.show_create_sequence = False
                if "sequence_steps" in st.session_state:
                    del st.session_state.sequence_steps
                st.rerun()
        
        if seq_submitted:
            if sequence_name and st.session_state.sequence_steps:
                success = create_email_sequence(
                    sequence_name, sequence_description, trigger_event, 
                    st.session_state.sequence_steps
                )
                
                if success:
                    create_sales_alert(f"Email sequence '{sequence_name}' created successfully!", "success")
                    st.session_state.show_create_sequence = False
                    if "sequence_steps" in st.session_state:
                        del st.session_state.sequence_steps
                    st.rerun()
                else:
                    create_sales_alert("Error creating sequence. Please try again.", "error")
            else:
                create_sales_alert("Please fill in sequence name and add at least one step.", "warning")

def create_email_analytics_tab():
    """Create the email analytics tab."""
    
    st.markdown("### 📊 Email Analytics")
    
    # Overall email performance
    email_analytics = get_email_analytics()
    
    # Performance metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        create_sales_metric_card(
            "Emails Sent",
            f"{email_analytics['total_sent']:,}",
            "Last 30 days",
            "positive"
        )
    
    with col2:
        create_sales_metric_card(
            "Open Rate",
            f"{email_analytics['open_rate']:.1f}%",
            f"Industry avg: 22%",
            "positive" if email_analytics['open_rate'] > 22 else "warning"
        )
    
    with col3:
        create_sales_metric_card(
            "Click Rate",
            f"{email_analytics['click_rate']:.1f}%",
            f"Industry avg: 3%",
            "positive" if email_analytics['click_rate'] > 3 else "warning"
        )
    
    with col4:
        create_sales_metric_card(
            "Response Rate", 
            f"{email_analytics['response_rate']:.1f}%",
            f"Target: 5%",
            "positive" if email_analytics['response_rate'] >= 5 else "warning"
        )
    
    with col5:
        create_sales_metric_card(
            "Bounce Rate",
            f"{email_analytics['bounce_rate']:.1f}%",
            f"Target: <2%",
            "positive" if email_analytics['bounce_rate'] < 2 else "warning"
        )
    
    # Charts and analytics
    st.markdown("---")
    
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        st.markdown("#### 📈 Email Performance Trend")
        
        # Mock trend data
        trend_data = pd.DataFrame({
            'Date': pd.date_range(start='2025-09-01', periods=30, freq='D'),
            'Sent': np.random.randint(50, 200, 30),
            'Opened': np.random.randint(10, 80, 30),
            'Clicked': np.random.randint(2, 20, 30)
        })
        
        fig_trend = px.line(
            trend_data, x='Date', y=['Sent', 'Opened', 'Clicked'],
            title="Daily Email Performance"
        )
        st.plotly_chart(fig_trend, use_container_width=True)
    
    with col_chart2:
        st.markdown("#### 🎯 Campaign Performance Comparison")
        
        # Mock campaign comparison data
        campaign_data = pd.DataFrame({
            'Campaign': ['Product Launch', 'Webinar Invite', 'Follow-up Series', 'Newsletter'],
            'Open Rate': [28.5, 22.1, 35.2, 18.7],
            'Click Rate': [4.2, 3.1, 6.8, 2.3]
        })
        
        fig_comparison = px.bar(
            campaign_data, x='Campaign', y=['Open Rate', 'Click Rate'],
            title="Campaign Performance Comparison",
            barmode='group'
        )
        st.plotly_chart(fig_comparison, use_container_width=True)
    
    # Top performing campaigns and templates
    st.markdown("---")
    
    col_top1, col_top2 = st.columns(2)
    
    with col_top1:
        st.markdown("#### 🏆 Top Performing Campaigns")
        
        top_campaigns = [
            {"name": "Product Demo Follow-up", "open_rate": 35.2, "response_rate": 8.1},
            {"name": "Webinar Series", "open_rate": 28.5, "response_rate": 6.3},
            {"name": "Case Study Share", "open_rate": 26.8, "response_rate": 5.9}
        ]
        
        for i, campaign in enumerate(top_campaigns, 1):
            st.markdown(f"**{i}. {campaign['name']}**")
            st.markdown(f"   📊 Open: {campaign['open_rate']:.1f}% | Response: {campaign['response_rate']:.1f}%")
    
    with col_top2:
        st.markdown("#### 📝 Top Performing Templates")
        
        top_templates = [
            {"name": "Follow-up After Demo", "usage": 45, "avg_open_rate": 32.1},
            {"name": "Cold Outreach", "usage": 38, "avg_open_rate": 24.7},
            {"name": "Proposal Follow-up", "usage": 29, "avg_open_rate": 28.3}
        ]
        
        for i, template in enumerate(top_templates, 1):
            st.markdown(f"**{i}. {template['name']}**")
            st.markdown(f"   📊 Used: {template['usage']} times | Open: {template['avg_open_rate']:.1f}%")

def create_email_settings_tab():
    """Create the email settings tab."""
    
    st.markdown("### ⚙️ Email Settings")
    
    # SMTP Configuration
    st.markdown("#### 📧 Email Configuration")
    
    with st.expander("📮 SMTP Settings", expanded=False):
        col_smtp1, col_smtp2 = st.columns(2)
        
        with col_smtp1:
            smtp_server = st.text_input("SMTP Server", value="smtp.gmail.com", placeholder="smtp.gmail.com")
            smtp_port = st.number_input("SMTP Port", value=587, min_value=1, max_value=65535)
            sender_email = st.text_input("Sender Email", placeholder="your-email@company.com")
        
        with col_smtp2:
            sender_name = st.text_input("Sender Name", placeholder="Your Name")
            sender_title = st.text_input("Sender Title", placeholder="Sales Manager")
            company_name = st.text_input("Company Name", placeholder="Your Company")
        
        if st.button("💾 Save SMTP Settings"):
            create_sales_alert("SMTP settings saved successfully!", "success")
    
    # Email preferences
    st.markdown("#### ⚙️ Email Preferences")
    
    col_pref1, col_pref2 = st.columns(2)
    
    with col_pref1:
        max_emails_per_day = st.number_input("Max Emails per Day", value=100, min_value=1, max_value=1000)
        email_delay_minutes = st.number_input("Delay Between Emails (minutes)", value=5, min_value=1, max_value=60)
        
    with col_pref2:
        business_hours_only = st.checkbox("Send during business hours only", value=True)
        
        if business_hours_only:
            business_start = st.time_input("Business Hours Start", value=datetime.strptime("09:00", "%H:%M").time())
            business_end = st.time_input("Business Hours End", value=datetime.strptime("17:00", "%H:%M").time())
    
    # Tracking and analytics
    st.markdown("#### 📊 Tracking Settings")
    
    col_track1, col_track2 = st.columns(2)
    
    with col_track1:
        track_opens = st.checkbox("Track Email Opens", value=True)
        track_clicks = st.checkbox("Track Link Clicks", value=True)
        
    with col_track2:
        track_responses = st.checkbox("Track Email Responses", value=True)
        track_bounces = st.checkbox("Track Email Bounces", value=True)
    
    # Unsubscribe and compliance
    st.markdown("#### 📜 Compliance Settings")
    
    include_unsubscribe = st.checkbox("Include Unsubscribe Link", value=True)
    
    if include_unsubscribe:
        unsubscribe_text = st.text_area(
            "Unsubscribe Footer Text",
            value="You received this email because you signed up for updates. You can unsubscribe at any time by clicking here.",
            height=100
        )
    
    # Save settings
    if st.button("💾 Save All Settings", use_container_width=True):
        create_sales_alert("Email settings saved successfully!", "success")

# Database helper functions

def get_campaign_statistics() -> Dict:
    """Get campaign statistics."""
    # Mock data - in real app would query database
    return {
        'active_campaigns': 5,
        'scheduled_campaigns': 2,
        'total_sent': 1247,
        'avg_open_rate': 24.8,
        'response_rate': 6.2
    }

def get_email_campaigns() -> List[Dict]:
    """Get all email campaigns."""
    # Mock data - in real app would query database
    return [
        {
            'id': 1,
            'name': 'Product Launch Announcement',
            'subject': 'Introducing Our New AI Platform',
            'campaign_type': 'announcement',
            'status': 'sent',
            'target_audience': 'All Prospects',
            'scheduled_date': None,
            'sent_count': 245,
            'open_rate': 28.5,
            'click_rate': 4.2,
            'response_rate': 6.1,
            'content': 'Hi {first_name},\n\nWe are excited to announce the launch of our new AI platform...'
        },
        {
            'id': 2,
            'name': 'Demo Follow-up Sequence',
            'subject': 'Thanks for your time today, {first_name}',
            'campaign_type': 'follow_up',
            'status': 'scheduled',
            'target_audience': 'Demo Attendees',
            'scheduled_date': '2025-10-24T10:00:00',
            'sent_count': 0,
            'open_rate': 0,
            'click_rate': 0,
            'response_rate': 0,
            'content': 'Hi {first_name},\n\nThank you for attending our demo today...'
        }
    ]

def create_email_campaign(name: str, subject: str, content: str, campaign_type: str, 
                         status: str, target_audience: str, scheduled_date: Optional[datetime]) -> bool:
    """Create a new email campaign."""
    # In real app, would insert into database
    return True

def send_campaign(campaign_id: int):
    """Send a campaign immediately."""
    # In real app, would update status and send emails
    pass

def cancel_campaign(campaign_id: int):
    """Cancel a scheduled campaign.""" 
    # In real app, would update status to cancelled
    pass

def delete_campaign(campaign_id: int) -> bool:
    """Delete a campaign."""
    # In real app, would delete from database
    return True

def get_template_statistics() -> Dict:
    """Get template statistics."""
    return {
        'total_templates': 12,
        'custom_templates': 8,
        'most_used_template': 'Cold Outreach',
        'most_used_count': 24,
        'categories': 6
    }

def get_email_templates() -> List[Dict]:
    """Get all email templates.""" 
    # Mock data - in real app would query database
    return [
        {
            'id': 1,
            'name': 'Cold Outreach',
            'category': 'prospecting',
            'subject_template': 'Quick question about {company_name}\'s {business_area}',
            'content_template': 'Hi {first_name},\n\nI noticed {company_name} is working on {business_area}...',
            'variables': '["first_name", "company_name", "business_area"]',
            'usage_count': 24
        },
        {
            'id': 2,
            'name': 'Follow-up After Demo',
            'category': 'follow_up',
            'subject_template': 'Thanks for your time today, {first_name}',
            'content_template': 'Hi {first_name},\n\nThank you for taking the time to meet with me today...',
            'variables': '["first_name", "company_name", "discussed_topic"]',
            'usage_count': 18
        }
    ]

def get_email_template(template_id: int) -> Dict:
    """Get a specific email template."""
    templates = get_email_templates()
    return next((t for t in templates if t['id'] == template_id), {})

def create_email_template(name: str, category: str, subject: str, content: str, variables: List[str]) -> bool:
    """Create a new email template."""
    # In real app, would insert into database
    return True

def duplicate_template(template_id: int) -> bool:
    """Duplicate an existing template."""
    # In real app, would create copy in database
    return True

def delete_template(template_id: int) -> bool:
    """Delete a template."""
    # In real app, would delete from database
    return True

def get_sequence_statistics() -> Dict:
    """Get sequence statistics."""
    return {
        'active_sequences': 3,
        'total_sequences': 5,
        'enrolled_prospects': 47,
        'completion_rate': 68.5
    }

def get_email_sequences() -> List[Dict]:
    """Get all email sequences."""
    return [
        {
            'id': 1,
            'name': 'New Lead Nurturing',
            'description': 'Welcome sequence for new prospects',
            'trigger_event': 'new_prospect',
            'is_active': True
        },
        {
            'id': 2, 
            'name': 'Demo Follow-up Series',
            'description': 'Follow-up sequence after demo completion',
            'trigger_event': 'demo_completed',
            'is_active': True
        }
    ]

def get_sequence_steps(sequence_id: int) -> List[Dict]:
    """Get steps for a sequence."""
    return [
        {
            'step_number': 1,
            'template_id': 1,
            'delay_days': 0,
            'delay_hours': 0
        },
        {
            'step_number': 2,
            'template_id': 2,
            'delay_days': 3,
            'delay_hours': 0
        }
    ]

def get_template_name(template_id: int) -> str:
    """Get template name by ID."""
    template = get_email_template(template_id)
    return template.get('name', f'Template {template_id}')

def create_email_sequence(name: str, description: str, trigger: str, steps: List[Dict]) -> bool:
    """Create a new email sequence."""
    # In real app, would insert into database
    return True

def toggle_sequence_status(sequence_id: int, is_active: bool):
    """Toggle sequence active status."""
    # In real app, would update database
    pass

def delete_sequence(sequence_id: int) -> bool:
    """Delete a sequence."""
    # In real app, would delete from database
    return True

def get_email_analytics() -> Dict:
    """Get email analytics data."""
    return {
        'total_sent': 1247,
        'open_rate': 24.8,
        'click_rate': 3.7,
        'response_rate': 6.2,
        'bounce_rate': 1.4
    }

def show_campaign_scheduler(campaign_id: int):
    """Show campaign scheduling modal."""
    st.markdown("---")
    st.markdown("#### 📅 Schedule Campaign")
    
    with st.form("schedule_campaign_form"):
        scheduled_datetime = st.datetime_input(
            "Schedule Date/Time",
            value=datetime.now() + timedelta(hours=1),
            min_value=datetime.now()
        )
        
        col_sched1, col_sched2 = st.columns(2)
        
        with col_sched1:
            if st.form_submit_button("📅 Schedule", use_container_width=True):
                # In real app, would update database
                create_sales_alert(f"Campaign scheduled for {scheduled_datetime.strftime('%m/%d/%Y %H:%M')}", "success")
                if "schedule_campaign_id" in st.session_state:
                    del st.session_state.schedule_campaign_id
                st.rerun()
        
        with col_sched2:
            if st.form_submit_button("❌ Cancel", use_container_width=True):
                if "schedule_campaign_id" in st.session_state:
                    del st.session_state.schedule_campaign_id
                st.rerun()

def show_campaign_details(campaign_id: int):
    """Show detailed campaign information."""
    st.markdown("---")
    st.markdown("#### 📊 Campaign Details")
    
    # Mock detailed campaign data
    st.markdown("**Campaign Performance:**")
    
    col_detail1, col_detail2, col_detail3 = st.columns(3)
    
    with col_detail1:
        st.metric("Emails Sent", "245")
        st.metric("Delivered", "242 (98.8%)")
    
    with col_detail2:
        st.metric("Opened", "69 (28.5%)")
        st.metric("Clicked", "10 (4.2%)")
    
    with col_detail3:
        st.metric("Responded", "15 (6.1%)")
        st.metric("Bounced", "3 (1.2%)")
    
    if st.button("❌ Close Details"):
        if "view_campaign_id" in st.session_state:
            del st.session_state.view_campaign_id
        st.rerun()

if __name__ == "__main__":
    create_email_campaign_interface()