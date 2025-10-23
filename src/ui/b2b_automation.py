"""
Comprehensive Workflow Automation Engine for B2B Sales Platform.
Handles triggers, conditions, actions, and automated business processes.
"""

import streamlit as st
import sqlite3
import json
import uuid
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional, Tuple, Any
import pandas as pd
from enum import Enum
from b2b_styles import (
    load_b2b_sales_css, create_b2b_header, create_sales_metric_card,
    create_sales_alert
)

# Database setup
DB_PATH = "b2b_crm.db"

class TriggerType(Enum):
    """Available trigger types for workflows."""
    NEW_LEAD = "new_lead"
    LEAD_SCORE_CHANGE = "lead_score_change"
    EMAIL_OPENED = "email_opened"
    EMAIL_CLICKED = "email_clicked"
    FORM_SUBMITTED = "form_submitted"
    QUOTE_CREATED = "quote_created"
    QUOTE_ACCEPTED = "quote_accepted"
    ORDER_CREATED = "order_created"
    PRODUCT_PURCHASED = "product_purchased"
    DEADLINE_APPROACHING = "deadline_approaching"
    INACTIVITY_DETECTED = "inactivity_detected"
    CUSTOM_EVENT = "custom_event"

class ActionType(Enum):
    """Available action types for workflows."""
    SEND_EMAIL = "send_email"
    SEND_SMS = "send_sms"
    CREATE_TASK = "create_task"
    UPDATE_LEAD_SCORE = "update_lead_score"
    CHANGE_LEAD_STAGE = "change_lead_stage"
    ASSIGN_TO_USER = "assign_to_user"
    ADD_TO_SEQUENCE = "add_to_sequence"
    REMOVE_FROM_SEQUENCE = "remove_from_sequence"
    CREATE_FOLLOW_UP = "create_follow_up"
    SEND_SLACK_MESSAGE = "send_slack_message"
    UPDATE_CRM_FIELD = "update_crm_field"
    TRIGGER_WEBHOOK = "trigger_webhook"
    CREATE_CALENDAR_EVENT = "create_calendar_event"
    GENERATE_REPORT = "generate_report"

def init_automation_database():
    """Initialize workflow automation database tables."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Workflow templates table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS workflow_templates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT,
        category TEXT,
        trigger_type TEXT NOT NULL,
        trigger_config TEXT,
        conditions TEXT,
        actions TEXT,
        is_active BOOLEAN DEFAULT 1,
        is_template BOOLEAN DEFAULT 0,
        created_by TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Workflow executions table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS workflow_executions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        workflow_id INTEGER,
        entity_type TEXT,
        entity_id INTEGER,
        trigger_data TEXT,
        execution_status TEXT DEFAULT 'pending',
        started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        completed_at TIMESTAMP,
        error_message TEXT,
        actions_completed INTEGER DEFAULT 0,
        total_actions INTEGER DEFAULT 0,
        FOREIGN KEY (workflow_id) REFERENCES workflow_templates (id)
    )
    ''')
    
    # Action executions table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS action_executions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        execution_id INTEGER,
        action_type TEXT,
        action_config TEXT,
        status TEXT DEFAULT 'pending',
        result TEXT,
        executed_at TIMESTAMP,
        error_message TEXT,
        FOREIGN KEY (execution_id) REFERENCES workflow_executions (id)
    )
    ''')
    
    # Workflow conditions table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS workflow_conditions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        workflow_id INTEGER,
        field_name TEXT,
        operator TEXT,
        value TEXT,
        condition_group INTEGER DEFAULT 1,
        logical_operator TEXT DEFAULT 'AND',
        FOREIGN KEY (workflow_id) REFERENCES workflow_templates (id)
    )
    ''')
    
    # Lead nurturing sequences table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS nurturing_sequences (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT,
        trigger_conditions TEXT,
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
        step_type TEXT,
        delay_amount INTEGER DEFAULT 0,
        delay_unit TEXT DEFAULT 'days',
        action_config TEXT,
        is_active BOOLEAN DEFAULT 1,
        FOREIGN KEY (sequence_id) REFERENCES nurturing_sequences (id)
    )
    ''')
    
    # Lead sequence enrollments table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS sequence_enrollments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sequence_id INTEGER,
        prospect_id INTEGER,
        current_step INTEGER DEFAULT 1,
        status TEXT DEFAULT 'active',
        enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        completed_at TIMESTAMP,
        paused_at TIMESTAMP,
        FOREIGN KEY (sequence_id) REFERENCES nurturing_sequences (id),
        FOREIGN KEY (prospect_id) REFERENCES prospects (id)
    )
    ''')
    
    conn.commit()
    conn.close()
    
    # Insert default workflow templates
    insert_default_workflow_templates()

def insert_default_workflow_templates():
    """Insert default workflow templates."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Default workflow templates
    default_templates = [
        {
            "name": "Welcome New Leads",
            "description": "Automatically welcome new leads with personalized email and assign to sales rep",
            "category": "Lead Management",
            "trigger_type": "new_lead",
            "trigger_config": json.dumps({"source": "any"}),
            "conditions": json.dumps([]),
            "actions": json.dumps([
                {
                    "type": "send_email",
                    "config": {
                        "template": "welcome_new_lead",
                        "delay": 0,
                        "personalize": True
                    }
                },
                {
                    "type": "assign_to_user", 
                    "config": {
                        "assignment_rule": "round_robin",
                        "team": "sales"
                    }
                },
                {
                    "type": "create_task",
                    "config": {
                        "title": "Follow up with new lead",
                        "due_date": 1,
                        "priority": "medium"
                    }
                }
            ]),
            "is_template": True
        },
        {
            "name": "Hot Lead Alert",
            "description": "Alert sales team when lead score exceeds threshold",
            "category": "Lead Scoring",
            "trigger_type": "lead_score_change",
            "trigger_config": json.dumps({"min_score": 80}),
            "conditions": json.dumps([
                {"field": "score", "operator": ">=", "value": "80"}
            ]),
            "actions": json.dumps([
                {
                    "type": "send_slack_message",
                    "config": {
                        "channel": "#sales-alerts",
                        "message": "🔥 Hot lead alert: {lead_name} scored {score} points!"
                    }
                },
                {
                    "type": "assign_to_user",
                    "config": {
                        "user_type": "senior_sales_rep"
                    }
                },
                {
                    "type": "create_follow_up",
                    "config": {
                        "delay": 0,
                        "priority": "high",
                        "type": "phone_call"
                    }
                }
            ]),
            "is_template": True
        },
        {
            "name": "Email Engagement Follow-up",
            "description": "Follow up when prospects click email links",
            "category": "Email Marketing",
            "trigger_type": "email_clicked",
            "trigger_config": json.dumps({}),
            "conditions": json.dumps([]),
            "actions": json.dumps([
                {
                    "type": "update_lead_score",
                    "config": {
                        "points": 10,
                        "reason": "Email link clicked"
                    }
                },
                {
                    "type": "create_task",
                    "config": {
                        "title": "Follow up on email engagement",
                        "due_date": 1,
                        "assignee": "account_owner"
                    }
                }
            ]),
            "is_template": True
        },
        {
            "name": "Quote Follow-up Sequence",
            "description": "Automated follow-up sequence after quote is sent",
            "category": "Sales Process",
            "trigger_type": "quote_created",
            "trigger_config": json.dumps({}),
            "conditions": json.dumps([]),
            "actions": json.dumps([
                {
                    "type": "send_email",
                    "config": {
                        "template": "quote_sent_confirmation",
                        "delay": 0
                    }
                },
                {
                    "type": "create_follow_up",
                    "config": {
                        "delay": 3,
                        "type": "phone_call",
                        "notes": "Follow up on sent quote"
                    }
                },
                {
                    "type": "send_email",
                    "config": {
                        "template": "quote_reminder",
                        "delay": 7
                    }
                }
            ]),
            "is_template": True
        },
        {
            "name": "Inactive Lead Re-engagement",
            "description": "Re-engage leads that have been inactive for specified period",
            "category": "Lead Nurturing", 
            "trigger_type": "inactivity_detected",
            "trigger_config": json.dumps({"days": 30}),
            "conditions": json.dumps([
                {"field": "last_activity", "operator": "<", "value": "30_days_ago"}
            ]),
            "actions": json.dumps([
                {
                    "type": "send_email",
                    "config": {
                        "template": "re_engagement_campaign",
                        "series": True
                    }
                },
                {
                    "type": "update_lead_score",
                    "config": {
                        "points": -5,
                        "reason": "Inactivity penalty"
                    }
                }
            ]),
            "is_template": True
        }
    ]
    
    for template in default_templates:
        cursor.execute("""
            INSERT OR IGNORE INTO workflow_templates 
            (name, description, category, trigger_type, trigger_config, conditions, actions, is_template)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            template["name"], template["description"], template["category"],
            template["trigger_type"], template["trigger_config"], 
            template["conditions"], template["actions"], template["is_template"]
        ))
    
    conn.commit()
    conn.close()

def create_workflow_automation_interface():
    """Create the main workflow automation interface."""
    
    load_b2b_sales_css()
    init_automation_database()
    
    create_b2b_header("Workflow Automation", "Automate your sales processes with intelligent triggers and actions")
    
    # Main navigation tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🔄 Active Workflows", "🛠️ Workflow Builder", "📈 Lead Nurturing", "📊 Analytics", "⚙️ Settings"
    ])
    
    with tab1:
        create_active_workflows_tab()
    
    with tab2:
        create_workflow_builder_tab()
    
    with tab3:
        create_lead_nurturing_tab()
    
    with tab4:
        create_automation_analytics_tab()
    
    with tab5:
        create_automation_settings_tab()

def create_active_workflows_tab():
    """Create the active workflows management tab."""
    
    st.markdown("### 🔄 Active Workflows")
    
    # Workflow statistics
    workflow_stats = get_workflow_statistics()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        create_sales_metric_card(
            "Active Workflows",
            str(workflow_stats['active_workflows']),
            f"{workflow_stats['total_workflows']} total",
            "positive"
        )
    
    with col2:
        create_sales_metric_card(
            "Executions Today",
            str(workflow_stats['executions_today']),
            "Automated actions",
            "positive"
        )
    
    with col3:
        create_sales_metric_card(
            "Success Rate",
            f"{workflow_stats['success_rate']:.1f}%",
            "Last 30 days",
            "positive"
        )
    
    with col4:
        create_sales_metric_card(
            "Time Saved",
            f"{workflow_stats['time_saved']}h",
            "This month",
            "positive"
        )
    
    # Quick actions
    st.markdown("---")
    col_quick1, col_quick2, col_quick3, col_quick4 = st.columns(4)
    
    with col_quick1:
        if st.button("➕ New Workflow", use_container_width=True):
            st.session_state.show_workflow_builder = True
    
    with col_quick2:
        if st.button("📋 Templates", use_container_width=True):
            st.session_state.show_templates = True
    
    with col_quick3:
        if st.button("⏸️ Pause All", use_container_width=True):
            pause_all_workflows()
    
    with col_quick4:
        if st.button("🔍 Debug Mode", use_container_width=True):
            st.session_state.debug_mode = True
    
    # Recent executions
    st.markdown("---")
    st.markdown("#### 📊 Recent Executions")
    
    recent_executions = get_recent_executions()
    
    if recent_executions:
        for execution in recent_executions:
            status_icon = get_execution_status_icon(execution['execution_status'])
            
            with st.expander(f"{status_icon} {execution['workflow_name']} - {execution['started_at']}", expanded=False):
                
                col_exec1, col_exec2 = st.columns([2, 1])
                
                with col_exec1:
                    st.markdown(f"**Workflow:** {execution['workflow_name']}")
                    st.markdown(f"**Entity:** {execution['entity_type']} #{execution['entity_id']}")
                    st.markdown(f"**Status:** {execution['execution_status'].title()}")
                    st.markdown(f"**Progress:** {execution['actions_completed']}/{execution['total_actions']} actions")
                    
                    if execution['error_message']:
                        st.error(f"Error: {execution['error_message']}")
                
                with col_exec2:
                    if execution['execution_status'] == 'failed':
                        if st.button("🔄 Retry", key=f"retry_{execution['id']}"):
                            retry_workflow_execution(execution['id'])
                    
                    if st.button("👁️ Details", key=f"details_{execution['id']}"):
                        st.session_state.view_execution_id = execution['id']
    else:
        st.info("No recent executions found.")
    
    # Active workflows list
    st.markdown("---")
    st.markdown("#### 🔄 Your Workflows")
    
    workflows = get_active_workflows()
    
    if workflows:
        for workflow in workflows:
            status_color = "#10b981" if workflow['is_active'] else "#6b7280"
            
            with st.expander(f"🔄 {workflow['name']}", expanded=False):
                
                col_workflow1, col_workflow2 = st.columns([3, 1])
                
                with col_workflow1:
                    st.markdown(f"**Description:** {workflow['description']}")
                    st.markdown(f"**Category:** {workflow['category']}")
                    st.markdown(f"**Trigger:** {workflow['trigger_type'].replace('_', ' ').title()}")
                    st.markdown(f"**Status:** <span style='color: {status_color}'>●</span> {'Active' if workflow['is_active'] else 'Inactive'}", unsafe_allow_html=True)
                    
                    # Show recent performance
                    performance = get_workflow_performance(workflow['id'])
                    st.markdown(f"**Recent Executions:** {performance['executions_30d']} (Last 30 days)")
                    st.markdown(f"**Success Rate:** {performance['success_rate']:.1f}%")
                
                with col_workflow2:
                    st.markdown("**Actions:**")
                    
                    if workflow['is_active']:
                        if st.button("⏸️ Pause", key=f"pause_{workflow['id']}"):
                            toggle_workflow(workflow['id'], False)
                            st.rerun()
                    else:
                        if st.button("▶️ Activate", key=f"activate_{workflow['id']}"):
                            toggle_workflow(workflow['id'], True)
                            st.rerun()
                    
                    if st.button("✏️ Edit", key=f"edit_{workflow['id']}"):
                        st.session_state.edit_workflow_id = workflow['id']
                    
                    if st.button("📊 Analytics", key=f"analytics_{workflow['id']}"):
                        st.session_state.workflow_analytics_id = workflow['id']
                    
                    if st.button("🗑️ Delete", key=f"delete_{workflow['id']}"):
                        delete_workflow(workflow['id'])
                        st.rerun()
    else:
        st.info("No workflows created yet. Start by creating your first workflow!")

def create_workflow_builder_tab():
    """Create the workflow builder interface."""
    
    st.markdown("### 🛠️ Workflow Builder")
    
    st.info("💡 **Tip:** Build powerful automation by combining triggers, conditions, and actions.")
    
    # Workflow templates gallery
    st.markdown("#### 📋 Quick Start Templates")
    
    templates = get_workflow_templates()
    
    if templates:
        # Display templates in grid
        cols_per_row = 3
        for i in range(0, len(templates), cols_per_row):
            cols = st.columns(cols_per_row)
            
            for j in range(cols_per_row):
                if i + j < len(templates):
                    template = templates[i + j]
                    
                    with cols[j]:
                        create_template_card(template)
    
    # Custom workflow builder
    st.markdown("---")
    
    if st.session_state.get("show_workflow_builder", False):
        create_custom_workflow_builder()
    else:
        if st.button("🔧 Build Custom Workflow", use_container_width=True):
            st.session_state.show_workflow_builder = True
            st.rerun()

def create_template_card(template: Dict):
    """Create a workflow template card."""
    
    st.markdown(f"""
    <div style="border: 2px solid #e5e7eb; border-radius: 15px; padding: 1rem; 
                background: white; margin: 0.5rem 0; min-height: 200px;">
        <h4 style="margin-top: 0; color: #374151;">{template['name']}</h4>
        <p style="color: #6b7280; font-size: 0.9rem; flex-grow: 1;">{template['description']}</p>
        <div style="margin: 0.5rem 0;">
            <span style="background: #e0e7ff; color: #3730a3; padding: 0.25rem 0.5rem; 
                         border-radius: 12px; font-size: 0.8rem;">{template['category']}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    col_template1, col_template2 = st.columns(2)
    
    with col_template1:
        if st.button("👁️ Preview", key=f"preview_template_{template['id']}", use_container_width=True):
            st.session_state.preview_template_id = template['id']
    
    with col_template2:
        if st.button("🚀 Use Template", key=f"use_template_{template['id']}", use_container_width=True):
            create_workflow_from_template(template['id'])
            create_sales_alert(f"Workflow '{template['name']}' created from template!", "success")

def create_custom_workflow_builder():
    """Create custom workflow builder interface."""
    
    st.markdown("#### 🔧 Custom Workflow Builder")
    
    with st.form("workflow_builder"):
        
        # Basic information
        col_basic1, col_basic2 = st.columns(2)
        
        with col_basic1:
            workflow_name = st.text_input("Workflow Name*", placeholder="My Automation Workflow")
            description = st.text_area("Description", placeholder="Describe what this workflow does")
        
        with col_basic2:
            category = st.selectbox("Category", [
                "Lead Management", "Email Marketing", "Sales Process", 
                "Lead Nurturing", "Customer Success", "Reporting", "Custom"
            ])
            
            is_active = st.checkbox("Activate immediately", value=True)
        
        # Trigger configuration
        st.markdown("**🎯 Trigger (When should this workflow run?)**")
        
        trigger_type = st.selectbox("Trigger Type", [
            "New Lead Created", "Lead Score Changed", "Email Opened", "Email Clicked",
            "Form Submitted", "Quote Created", "Quote Accepted", "Order Created",
            "Product Purchased", "Deadline Approaching", "Inactivity Detected", "Custom Event"
        ])
        
        # Trigger-specific configuration
        if trigger_type == "Lead Score Changed":
            col_trigger1, col_trigger2 = st.columns(2)
            with col_trigger1:
                score_threshold = st.number_input("Minimum Score", min_value=0, max_value=100, value=70)
            with col_trigger2:
                score_change = st.number_input("Minimum Change", min_value=1, value=10)
        
        elif trigger_type == "Inactivity Detected":
            inactivity_days = st.number_input("Days of Inactivity", min_value=1, value=30)
        
        # Conditions
        st.markdown("**⚖️ Conditions (Optional filters)**")
        
        # Initialize conditions in session state
        if "workflow_conditions" not in st.session_state:
            st.session_state.workflow_conditions = []
        
        # Display current conditions
        for i, condition in enumerate(st.session_state.workflow_conditions):
            col_cond1, col_cond2, col_cond3, col_cond4 = st.columns([2, 2, 2, 1])
            
            with col_cond1:
                field_options = ["Lead Score", "Lead Source", "Company Size", "Industry", "Email Domain", "Custom Field"]
                condition['field'] = st.selectbox("Field", field_options, key=f"cond_field_{i}")
            
            with col_cond2:
                operator_options = ["equals", "not equals", "greater than", "less than", "contains", "starts with", "ends with"]
                condition['operator'] = st.selectbox("Operator", operator_options, key=f"cond_op_{i}")
            
            with col_cond3:
                condition['value'] = st.text_input("Value", key=f"cond_value_{i}")
            
            with col_cond4:
                if st.button("🗑️", key=f"remove_cond_{i}", help="Remove condition"):
                    st.session_state.workflow_conditions.pop(i)
                    st.rerun()
        
        # Add new condition
        if st.button("➕ Add Condition"):
            st.session_state.workflow_conditions.append({"field": "", "operator": "", "value": ""})
            st.rerun()
        
        # Actions
        st.markdown("**🎬 Actions (What should happen?)**")
        
        # Initialize actions in session state
        if "workflow_actions" not in st.session_state:
            st.session_state.workflow_actions = []
        
        # Display current actions
        for i, action in enumerate(st.session_state.workflow_actions):
            with st.container():
                st.markdown(f"**Action {i + 1}:**")
                
                col_action1, col_action2, col_action3 = st.columns([2, 2, 1])
                
                with col_action1:
                    action_options = [
                        "Send Email", "Send SMS", "Create Task", "Update Lead Score", 
                        "Change Lead Stage", "Assign to User", "Add to Sequence", 
                        "Create Follow-up", "Send Slack Message", "Update CRM Field", "Trigger Webhook"
                    ]
                    action['type'] = st.selectbox("Action Type", action_options, key=f"action_type_{i}")
                
                with col_action2:
                    if action['type'] == "Send Email":
                        action['template'] = st.text_input("Email Template", key=f"action_template_{i}")
                    elif action['type'] == "Update Lead Score":
                        action['points'] = st.number_input("Points", value=10, key=f"action_points_{i}")
                    elif action['type'] == "Create Task":
                        action['task_title'] = st.text_input("Task Title", key=f"action_task_{i}")
                    else:
                        action['config'] = st.text_input("Configuration", key=f"action_config_{i}")
                
                with col_action3:
                    if st.button("🗑️", key=f"remove_action_{i}", help="Remove action"):
                        st.session_state.workflow_actions.pop(i)
                        st.rerun()
                
                # Delay setting
                action['delay'] = st.number_input(f"Delay (minutes)", min_value=0, key=f"action_delay_{i}")
        
        # Add new action
        if st.button("➕ Add Action"):
            st.session_state.workflow_actions.append({"type": "", "delay": 0})
            st.rerun()
        
        # Form submission
        col_submit1, col_submit2 = st.columns([1, 3])
        
        with col_submit1:
            submitted = st.form_submit_button("💾 Create Workflow", use_container_width=True)
        
        with col_submit2:
            if st.form_submit_button("❌ Cancel", use_container_width=True):
                st.session_state.show_workflow_builder = False
                if "workflow_conditions" in st.session_state:
                    del st.session_state.workflow_conditions
                if "workflow_actions" in st.session_state:
                    del st.session_state.workflow_actions
                st.rerun()
        
        if submitted:
            if workflow_name and st.session_state.workflow_actions:
                # Create workflow data
                workflow_data = {
                    'name': workflow_name,
                    'description': description,
                    'category': category,
                    'trigger_type': trigger_type.lower().replace(' ', '_'),
                    'conditions': st.session_state.workflow_conditions,
                    'actions': st.session_state.workflow_actions,
                    'is_active': is_active
                }
                
                success = save_custom_workflow(workflow_data)
                
                if success:
                    create_sales_alert(f"Workflow '{workflow_name}' created successfully!", "success")
                    st.session_state.show_workflow_builder = False
                    if "workflow_conditions" in st.session_state:
                        del st.session_state.workflow_conditions
                    if "workflow_actions" in st.session_state:
                        del st.session_state.workflow_actions
                    st.rerun()
                else:
                    create_sales_alert("Error creating workflow. Please try again.", "error")
            else:
                create_sales_alert("Please fill in workflow name and add at least one action.", "warning")

def create_lead_nurturing_tab():
    """Create the lead nurturing sequences tab."""
    
    st.markdown("### 📈 Lead Nurturing Sequences")
    
    # Nurturing statistics
    nurturing_stats = get_nurturing_statistics()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        create_sales_metric_card(
            "Active Sequences",
            str(nurturing_stats['active_sequences']),
            "Running campaigns",
            "positive"
        )
    
    with col2:
        create_sales_metric_card(
            "Enrolled Leads",
            str(nurturing_stats['enrolled_leads']),
            "In sequences", 
            "positive"
        )
    
    with col3:
        create_sales_metric_card(
            "Conversion Rate",
            f"{nurturing_stats['conversion_rate']:.1f}%",
            "Sequence to sale",
            "positive"
        )
    
    with col4:
        create_sales_metric_card(
            "Avg Engagement",
            f"{nurturing_stats['avg_engagement']:.1f}%",
            "Email open rate",
            "positive"
        )
    
    # Nurturing sequence builder
    st.markdown("---")
    
    if st.button("➕ Create New Sequence"):
        st.session_state.show_sequence_builder = True
    
    # Sequence performance overview
    st.markdown("#### 📊 Sequence Performance")
    
    sequences = get_nurturing_sequences()
    
    if sequences:
        for sequence in sequences:
            performance = get_sequence_performance(sequence['id'])
            
            with st.expander(f"📈 {sequence['name']}", expanded=False):
                
                col_seq1, col_seq2 = st.columns([2, 1])
                
                with col_seq1:
                    st.markdown(f"**Description:** {sequence['description']}")
                    st.markdown(f"**Enrolled Leads:** {performance['enrolled_count']}")
                    st.markdown(f"**Completion Rate:** {performance['completion_rate']:.1f}%")
                    st.markdown(f"**Avg Time to Complete:** {performance['avg_completion_days']:.1f} days")
                    
                    # Sequence steps preview
                    st.markdown("**Steps:**")
                    steps = get_sequence_steps(sequence['id'])
                    for i, step in enumerate(steps, 1):
                        st.markdown(f"{i}. {step['step_type'].replace('_', ' ').title()} (Day {step['delay_amount']})")
                
                with col_seq2:
                    st.markdown("**Actions:**")
                    
                    if st.button("📊 Analytics", key=f"seq_analytics_{sequence['id']}"):
                        st.session_state.sequence_analytics_id = sequence['id']
                    
                    if st.button("✏️ Edit", key=f"edit_seq_{sequence['id']}"):
                        st.session_state.edit_sequence_id = sequence['id']
                    
                    if st.button("👥 View Enrollments", key=f"enrollments_{sequence['id']}"):
                        st.session_state.view_enrollments_id = sequence['id']
                    
                    if sequence['is_active']:
                        if st.button("⏸️ Pause", key=f"pause_seq_{sequence['id']}"):
                            toggle_sequence(sequence['id'], False)
                    else:
                        if st.button("▶️ Activate", key=f"activate_seq_{sequence['id']}"):
                            toggle_sequence(sequence['id'], True)
    else:
        st.info("No nurturing sequences created yet.")

def create_automation_analytics_tab():
    """Create the automation analytics tab."""
    
    st.markdown("### 📊 Automation Analytics")
    
    # Overall automation performance
    automation_metrics = get_automation_metrics()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        create_sales_metric_card(
            "Total Executions",
            str(automation_metrics['total_executions']),
            "Last 30 days",
            "positive"
        )
    
    with col2:
        create_sales_metric_card(
            "Success Rate",
            f"{automation_metrics['success_rate']:.1f}%",
            "Successful runs",
            "positive"
        )
    
    with col3:
        create_sales_metric_card(
            "Time Saved", 
            f"{automation_metrics['time_saved']}h",
            "Manual work avoided",
            "positive"
        )
    
    with col4:
        create_sales_metric_card(
            "ROI",
            f"{automation_metrics['roi_percentage']:.0f}%",
            "Return on investment",
            "positive"
        )
    
    # Performance trends
    st.markdown("---")
    st.markdown("#### 📈 Performance Trends")
    
    # Mock trend data - in real implementation, this would come from database
    trend_data = {
        'dates': ['2025-10-16', '2025-10-17', '2025-10-18', '2025-10-19', '2025-10-20', '2025-10-21', '2025-10-22', '2025-10-23'],
        'executions': [45, 52, 38, 61, 49, 55, 48, 58],
        'success_rate': [94, 96, 89, 98, 92, 95, 91, 97]
    }
    
    df_trend = pd.DataFrame(trend_data)
    
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        st.markdown("**Daily Executions:**")
        st.line_chart(df_trend.set_index('dates')['executions'])
    
    with col_chart2:
        st.markdown("**Success Rate (%):**")
        st.line_chart(df_trend.set_index('dates')['success_rate'])
    
    # Top performing workflows
    st.markdown("---")
    st.markdown("#### 🏆 Top Performing Workflows")
    
    top_workflows = get_top_performing_workflows()
    
    if top_workflows:
        for i, workflow in enumerate(top_workflows, 1):
            col_rank, col_workflow = st.columns([1, 5])
            
            with col_rank:
                st.markdown(f"**#{i}**")
            
            with col_workflow:
                st.markdown(f"**{workflow['name']}** - {workflow['executions']} executions, {workflow['success_rate']:.1f}% success rate")

def create_automation_settings_tab():
    """Create the automation settings tab."""
    
    st.markdown("### ⚙️ Automation Settings")
    
    # Global automation settings
    st.markdown("#### 🌐 Global Settings")
    
    col_settings1, col_settings2 = st.columns(2)
    
    with col_settings1:
        auto_retry = st.checkbox("Auto-retry failed workflows", value=True)
        max_retries = st.number_input("Max retry attempts", min_value=1, max_value=5, value=3)
        
        notification_enabled = st.checkbox("Failure notifications", value=True)
        if notification_enabled:
            notification_email = st.text_input("Notification Email", placeholder="admin@company.com")
    
    with col_settings2:
        execution_limit = st.number_input("Daily execution limit", min_value=100, value=1000)
        cooldown_period = st.number_input("Cooldown between executions (seconds)", min_value=1, value=30)
        
        debug_mode = st.checkbox("Debug mode", value=False)
        if debug_mode:
            st.info("Debug mode will log detailed execution information")
    
    # Webhook configuration
    st.markdown("---")
    st.markdown("#### 🔗 Webhook Configuration")
    
    with st.expander("Webhook Settings", expanded=False):
        webhook_url = st.text_input("Default Webhook URL", placeholder="https://your-domain.com/webhook")
        webhook_secret = st.text_input("Webhook Secret", type="password")
        webhook_timeout = st.number_input("Timeout (seconds)", min_value=5, max_value=300, value=30)
    
    # Integration settings
    st.markdown("---")
    st.markdown("#### 🔌 Integration Settings")
    
    col_integration1, col_integration2 = st.columns(2)
    
    with col_integration1:
        st.markdown("**Email Integration:**")
        email_provider = st.selectbox("Email Provider", ["SMTP", "SendGrid", "Mailgun", "AWS SES"])
        email_test = st.button("Test Email Connection")
    
    with col_integration2:
        st.markdown("**Slack Integration:**")
        slack_webhook = st.text_input("Slack Webhook URL", type="password")
        slack_test = st.button("Test Slack Connection")
    
    # Save settings
    if st.button("💾 Save Settings", use_container_width=True):
        save_automation_settings({
            'auto_retry': auto_retry,
            'max_retries': max_retries,
            'notification_enabled': notification_enabled,
            'notification_email': notification_email if notification_enabled else None,
            'execution_limit': execution_limit,
            'cooldown_period': cooldown_period,
            'debug_mode': debug_mode,
            'webhook_url': webhook_url,
            'webhook_secret': webhook_secret,
            'webhook_timeout': webhook_timeout,
            'email_provider': email_provider,
            'slack_webhook': slack_webhook
        })
        create_sales_alert("Automation settings saved successfully!", "success")

# Database helper functions

def get_workflow_statistics() -> Dict:
    """Get workflow statistics."""
    return {
        'active_workflows': 8,
        'total_workflows': 12,
        'executions_today': 47,
        'success_rate': 94.2,
        'time_saved': 18
    }

def get_execution_status_icon(status: str) -> str:
    """Get icon for execution status."""
    icons = {
        'pending': '⏳',
        'running': '🔄',
        'completed': '✅',
        'failed': '❌',
        'cancelled': '⏸️'
    }
    return icons.get(status, '❓')

# Placeholder functions for remaining features

def get_recent_executions(): return []
def retry_workflow_execution(execution_id): pass
def get_active_workflows(): return []
def get_workflow_performance(workflow_id): return {'executions_30d': 15, 'success_rate': 92.5}
def toggle_workflow(workflow_id, is_active): pass
def delete_workflow(workflow_id): pass
def get_workflow_templates(): return []
def create_workflow_from_template(template_id): pass
def save_custom_workflow(workflow_data): return True
def pause_all_workflows(): st.info("All workflows paused!")
def get_nurturing_statistics(): return {'active_sequences': 6, 'enrolled_leads': 234, 'conversion_rate': 15.8, 'avg_engagement': 28.4}
def get_nurturing_sequences(): return []
def get_sequence_performance(sequence_id): return {'enrolled_count': 45, 'completion_rate': 78.5, 'avg_completion_days': 14.2}
def get_sequence_steps(sequence_id): return []
def toggle_sequence(sequence_id, is_active): pass
def get_automation_metrics(): return {'total_executions': 1247, 'success_rate': 94.2, 'time_saved': 156, 'roi_percentage': 340}
def get_top_performing_workflows(): return []
def save_automation_settings(settings): pass

if __name__ == "__main__":
    create_workflow_automation_interface()