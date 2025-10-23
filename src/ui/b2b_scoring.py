"""
Intelligent Lead Scoring Engine for B2B sales.
Scores leads based on demographic, behavioral, and engagement data.
"""

import streamlit as st
import sqlite3
from datetime import datetime, timedelta, date
from typing import Dict, List, Optional, Tuple
import pandas as pd
import json
from b2b_styles import (
    load_b2b_sales_css, create_b2b_header, create_sales_metric_card,
    create_sales_alert
)

# Database setup
DB_PATH = "b2b_crm.db"

def init_lead_scoring_database():
    """Initialize lead scoring database tables."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Scoring criteria table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS scoring_criteria (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category TEXT NOT NULL,
        factor TEXT NOT NULL,
        max_points INTEGER DEFAULT 10,
        weight REAL DEFAULT 1.0,
        is_active BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Scoring history table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS scoring_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        prospect_id INTEGER,
        total_score INTEGER,
        demographic_score INTEGER,
        behavioral_score INTEGER,
        engagement_score INTEGER,
        score_breakdown TEXT,
        calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (prospect_id) REFERENCES prospects (id)
    )
    ''')
    
    # Lead scoring rules table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS scoring_rules (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        rule_name TEXT NOT NULL,
        rule_type TEXT DEFAULT 'conditional',
        conditions TEXT NOT NULL,
        points INTEGER DEFAULT 0,
        is_active BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    conn.commit()
    conn.close()
    
    # Insert default scoring criteria
    insert_default_scoring_criteria()

def insert_default_scoring_criteria():
    """Insert default scoring criteria."""
    default_criteria = [
        # Demographic factors
        ('demographic', 'company_size', 20, 1.5),
        ('demographic', 'industry_match', 15, 1.2),
        ('demographic', 'job_title', 15, 1.3),
        ('demographic', 'decision_maker', 25, 2.0),
        ('demographic', 'budget_authority', 20, 1.8),
        
        # Behavioral factors
        ('behavioral', 'website_visits', 10, 1.0),
        ('behavioral', 'content_downloads', 15, 1.2),
        ('behavioral', 'webinar_attendance', 20, 1.5),
        ('behavioral', 'demo_request', 30, 2.0),
        ('behavioral', 'pricing_page_visit', 25, 1.8),
        
        # Engagement factors
        ('engagement', 'email_opens', 5, 0.8),
        ('engagement', 'email_clicks', 10, 1.0),
        ('engagement', 'response_rate', 20, 1.5),
        ('engagement', 'meeting_attendance', 25, 1.8),
        ('engagement', 'follow_up_engagement', 15, 1.2)
    ]
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    for category, factor, max_points, weight in default_criteria:
        cursor.execute("""
            INSERT OR IGNORE INTO scoring_criteria (category, factor, max_points, weight)
            VALUES (?, ?, ?, ?)
        """, (category, factor, max_points, weight))
    
    conn.commit()
    conn.close()

def create_lead_scoring_interface():
    """Create the lead scoring interface."""
    
    load_b2b_sales_css()
    init_lead_scoring_database()
    
    create_b2b_header("Lead Scoring Engine", "Intelligent lead qualification and prioritization system")
    
    # Main navigation tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "🎯 Lead Scores", "⚙️ Scoring Rules", "📊 Scoring Analytics", "🔧 Configuration"
    ])
    
    with tab1:
        create_lead_scores_tab()
    
    with tab2:
        create_scoring_rules_tab()
    
    with tab3:
        create_scoring_analytics_tab()
    
    with tab4:
        create_scoring_configuration_tab()

def create_lead_scores_tab():
    """Create the lead scores overview tab."""
    
    st.markdown("### 🎯 Lead Scoring Dashboard")
    
    # Scoring overview metrics
    scoring_stats = get_scoring_statistics()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        create_sales_metric_card(
            "Hot Leads",
            str(scoring_stats['hot_leads']),
            f"Score ≥ {scoring_stats['hot_threshold']}",
            "positive"
        )
    
    with col2:
        create_sales_metric_card(
            "Warm Leads",
            str(scoring_stats['warm_leads']),
            f"Score {scoring_stats['warm_min']}-{scoring_stats['warm_max']}",
            "warning"
        )
    
    with col3:
        create_sales_metric_card(
            "Cold Leads", 
            str(scoring_stats['cold_leads']),
            f"Score < {scoring_stats['cold_threshold']}",
            "neutral"
        )
    
    with col4:
        create_sales_metric_card(
            "Avg Score",
            f"{scoring_stats['avg_score']:.1f}",
            f"Out of {scoring_stats['max_score']}",
            "positive"
        )
    
    # Action buttons
    st.markdown("---")
    col_action1, col_action2, col_action3 = st.columns([1, 1, 2])
    
    with col_action1:
        if st.button("🔄 Recalculate All Scores", use_container_width=True):
            recalculate_all_scores()
            create_sales_alert("All lead scores have been recalculated!", "success")
            st.rerun()
    
    with col_action2:
        if st.button("📊 Export Scores", use_container_width=True):
            st.info("Export functionality coming soon!")
    
    # Lead scores table
    st.markdown("---")
    st.markdown("#### 📋 Lead Scores by Prospect")
    
    # Filters
    col_filter1, col_filter2, col_filter3 = st.columns(3)
    
    with col_filter1:
        score_filter = st.selectbox("Score Range", [
            "All Scores", "Hot (80+)", "Warm (50-79)", "Cold (0-49)"
        ])
    
    with col_filter2:
        sort_by = st.selectbox("Sort By", [
            "Total Score (High to Low)", "Total Score (Low to High)", 
            "Name (A-Z)", "Industry", "Recent Activity"
        ])
    
    with col_filter3:
        if st.button("🔍 Apply Filters"):
            pass
    
    # Get scored prospects
    scored_prospects = get_scored_prospects(score_filter, sort_by)
    
    if scored_prospects:
        for prospect in scored_prospects:
            score_color = get_score_color(prospect['total_score'])
            temperature = get_lead_temperature(prospect['total_score'])
            
            with st.expander(f"🎯 {prospect['name']} - {temperature} ({prospect['total_score']}/100)", expanded=False):
                
                col_score1, col_score2 = st.columns([2, 1])
                
                with col_score1:
                    st.markdown(f"**Company:** {prospect['company']}")
                    st.markdown(f"**Industry:** {prospect['industry']}")
                    st.markdown(f"**Title:** {prospect['title']}")
                    st.markdown(f"**Email:** {prospect['email']}")
                    
                    # Score breakdown
                    st.markdown("**Score Breakdown:**")
                    breakdown = json.loads(prospect['score_breakdown'])
                    
                    col_breakdown1, col_breakdown2, col_breakdown3 = st.columns(3)
                    
                    with col_breakdown1:
                        st.markdown(f"🏢 **Demographic:** {breakdown.get('demographic', 0)}")
                        
                    with col_breakdown2:
                        st.markdown(f"🎯 **Behavioral:** {breakdown.get('behavioral', 0)}")
                    
                    with col_breakdown3:
                        st.markdown(f"💬 **Engagement:** {breakdown.get('engagement', 0)}")
                
                with col_score2:
                    # Visual score representation
                    st.markdown(f"""
                    <div style="text-align: center;">
                        <div style="background: {score_color}; color: white; padding: 20px; border-radius: 50%; 
                                    width: 100px; height: 100px; margin: 0 auto; display: flex; align-items: center; 
                                    justify-content: center; font-size: 24px; font-weight: bold;">
                            {prospect['total_score']}
                        </div>
                        <h4 style="margin-top: 10px; color: {score_color};">{temperature}</h4>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Last updated
                    calculated_at = datetime.fromisoformat(prospect['calculated_at'])
                    st.markdown(f"**Last Updated:** {calculated_at.strftime('%m/%d/%Y %H:%M')}")
                
                # Action buttons for each prospect
                col_prospect_btn1, col_prospect_btn2, col_prospect_btn3, col_prospect_btn4 = st.columns(4)
                
                with col_prospect_btn1:
                    if st.button(f"🔄 Recalculate", key=f"recalc_{prospect['id']}"):
                        recalculate_prospect_score(prospect['id'])
                        create_sales_alert(f"Score recalculated for {prospect['name']}", "success")
                        st.rerun()
                
                with col_prospect_btn2:
                    if st.button(f"📞 Contact", key=f"contact_{prospect['id']}"):
                        st.session_state.contact_prospect_id = prospect['id']
                
                with col_prospect_btn3:
                    if st.button(f"📋 View History", key=f"history_{prospect['id']}"):
                        st.session_state.view_scoring_history_id = prospect['id']
                
                with col_prospect_btn4:
                    if st.button(f"✏️ Edit Score", key=f"edit_score_{prospect['id']}"):
                        st.session_state.edit_score_id = prospect['id']
    
    else:
        st.info("No scored prospects found. Make sure to have prospects in the system and run scoring calculations.")
    
    # Scoring history modal
    if st.session_state.get("view_scoring_history_id"):
        show_scoring_history_modal(st.session_state.view_scoring_history_id)

def create_scoring_rules_tab():
    """Create the scoring rules management tab."""
    
    st.markdown("### ⚙️ Scoring Rules Engine")
    
    st.info("📋 **Scoring Rules** define how points are awarded based on prospect characteristics and behaviors.")
    
    # Rules overview
    rules_stats = get_rules_statistics()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        create_sales_metric_card(
            "Active Rules",
            str(rules_stats['active_rules']),
            f"{rules_stats['total_rules']} total",
            "positive"
        )
    
    with col2:
        create_sales_metric_card(
            "Rule Categories",
            str(rules_stats['categories']),
            "Different types",
            "positive"
        )
    
    with col3:
        create_sales_metric_card(
            "Avg Points/Rule",
            f"{rules_stats['avg_points']:.1f}",
            "Points awarded",
            "positive"
        )
    
    # Create rule button
    if st.button("➕ Create New Rule"):
        st.session_state.show_create_rule = True
    
    # Create rule form
    if st.session_state.get("show_create_rule", False):
        create_rule_form()
    
    # Existing rules by category
    st.markdown("---")
    st.markdown("#### 📋 Scoring Rules")
    
    rules = get_scoring_rules()
    
    if rules:
        # Group rules by category
        categories = list(set([rule['category'] for rule in rules]))
        
        for category in categories:
            st.markdown(f"#### 📁 {category.title()} Rules")
            
            category_rules = [rule for rule in rules if rule['category'] == category]
            
            for rule in category_rules:
                status_icon = "✅" if rule['is_active'] else "❌"
                
                with st.expander(f"{status_icon} {rule['rule_name']} ({rule['points']} points)", expanded=False):
                    
                    col_rule1, col_rule2 = st.columns([2, 1])
                    
                    with col_rule1:
                        st.markdown(f"**Type:** {rule['rule_type'].replace('_', ' ').title()}")
                        
                        # Parse and display conditions
                        try:
                            conditions = json.loads(rule['conditions'])
                            st.markdown("**Conditions:**")
                            
                            for condition in conditions:
                                if isinstance(condition, dict):
                                    field = condition.get('field', 'N/A')
                                    operator = condition.get('operator', 'N/A')
                                    value = condition.get('value', 'N/A')
                                    st.markdown(f"• {field} {operator} {value}")
                                else:
                                    st.markdown(f"• {condition}")
                                    
                        except (json.JSONDecodeError, TypeError):
                            st.markdown(f"**Conditions:** {rule['conditions']}")
                        
                        st.markdown(f"**Points Awarded:** {rule['points']}")
                        st.markdown(f"**Created:** {rule['created_at']}")
                    
                    with col_rule2:
                        st.markdown("**Actions:**")
                        
                        if rule['is_active']:
                            if st.button(f"⏸️ Deactivate", key=f"deactivate_rule_{rule['id']}"):
                                toggle_rule_status(rule['id'], False)
                                create_sales_alert(f"Rule '{rule['rule_name']}' deactivated", "warning")
                                st.rerun()
                        else:
                            if st.button(f"▶️ Activate", key=f"activate_rule_{rule['id']}"):
                                toggle_rule_status(rule['id'], True)
                                create_sales_alert(f"Rule '{rule['rule_name']}' activated", "success")
                                st.rerun()
                        
                        if st.button(f"✏️ Edit", key=f"edit_rule_{rule['id']}"):
                            st.session_state.edit_rule_id = rule['id']
                        
                        if st.button(f"🗑️ Delete", key=f"delete_rule_{rule['id']}"):
                            if delete_scoring_rule(rule['id']):
                                create_sales_alert(f"Rule '{rule['rule_name']}' deleted", "success")
                                st.rerun()
    else:
        st.info("No scoring rules created yet. Create your first rule to get started!")

def create_rule_form():
    """Create the scoring rule creation form."""
    
    st.markdown("---")
    st.markdown("#### ➕ Create Scoring Rule")
    
    with st.form("create_rule_form"):
        
        col_rule_form1, col_rule_form2 = st.columns(2)
        
        with col_rule_form1:
            rule_name = st.text_input("Rule Name*", placeholder="C-Level Executive")
            rule_category = st.selectbox("Category", [
                "demographic", "behavioral", "engagement", "firmographic", "technographic"
            ])
            
            rule_type = st.selectbox("Rule Type", [
                "conditional", "threshold", "pattern_match", "scoring_model"
            ])
        
        with col_rule_form2:
            points = st.number_input("Points to Award", min_value=-50, max_value=100, value=10)
            
            is_active = st.checkbox("Activate Rule", value=True)
        
        # Rule conditions builder
        st.markdown("**Rule Conditions:**")
        
        # Initialize conditions in session state
        if "rule_conditions" not in st.session_state:
            st.session_state.rule_conditions = [{"field": "", "operator": "", "value": ""}]
        
        for i, condition in enumerate(st.session_state.rule_conditions):
            st.markdown(f"**Condition {i + 1}:**")
            
            col_cond1, col_cond2, col_cond3, col_cond4 = st.columns([3, 2, 2, 1])
            
            with col_cond1:
                condition["field"] = st.selectbox(
                    "Field",
                    ["title", "company_size", "industry", "email_domain", "lead_source", 
                     "website_visits", "email_opens", "content_downloads"],
                    key=f"field_{i}"
                )
            
            with col_cond2:
                condition["operator"] = st.selectbox(
                    "Operator", 
                    ["equals", "contains", "greater_than", "less_than", "in_list"],
                    key=f"operator_{i}"
                )
            
            with col_cond3:
                condition["value"] = st.text_input("Value", key=f"value_{i}")
            
            with col_cond4:
                if len(st.session_state.rule_conditions) > 1:
                    if st.button("🗑️", key=f"remove_condition_{i}", help="Remove condition"):
                        st.session_state.rule_conditions.pop(i)
                        st.rerun()
        
        # Add condition button
        if st.button("➕ Add Condition"):
            st.session_state.rule_conditions.append({"field": "", "operator": "", "value": ""})
            st.rerun()
        
        # Form submission
        col_rule_submit1, col_rule_submit2 = st.columns([1, 3])
        
        with col_rule_submit1:
            rule_submitted = st.form_submit_button("💾 Create Rule", use_container_width=True)
        
        with col_rule_submit2:
            if st.form_submit_button("❌ Cancel", use_container_width=True):
                st.session_state.show_create_rule = False
                if "rule_conditions" in st.session_state:
                    del st.session_state.rule_conditions
                st.rerun()
        
        if rule_submitted:
            if rule_name and st.session_state.rule_conditions:
                # Validate conditions
                valid_conditions = [
                    cond for cond in st.session_state.rule_conditions 
                    if cond["field"] and cond["operator"] and cond["value"]
                ]
                
                if valid_conditions:
                    success = create_scoring_rule(
                        rule_name, rule_category, rule_type, valid_conditions, points, is_active
                    )
                    
                    if success:
                        create_sales_alert(f"Scoring rule '{rule_name}' created successfully!", "success")
                        st.session_state.show_create_rule = False
                        if "rule_conditions" in st.session_state:
                            del st.session_state.rule_conditions
                        st.rerun()
                    else:
                        create_sales_alert("Error creating rule. Please try again.", "error")
                else:
                    create_sales_alert("Please add at least one complete condition.", "warning")
            else:
                create_sales_alert("Please fill in rule name and add conditions.", "warning")

def create_scoring_analytics_tab():
    """Create the scoring analytics tab."""
    
    st.markdown("### 📊 Lead Scoring Analytics")
    
    # Score distribution analysis
    st.markdown("#### 📈 Score Distribution")
    
    score_distribution = get_score_distribution()
    
    if score_distribution:
        col_dist1, col_dist2 = st.columns(2)
        
        with col_dist1:
            # Score ranges
            st.markdown("**Lead Distribution by Temperature:**")
            
            for temp_range in score_distribution['by_temperature']:
                percentage = (temp_range['count'] / score_distribution['total_leads']) * 100
                st.markdown(f"• **{temp_range['temperature']}**: {temp_range['count']} leads ({percentage:.1f}%)")
        
        with col_dist2:
            st.markdown("**Score Statistics:**")
            stats = score_distribution['statistics']
            
            st.markdown(f"• **Highest Score**: {stats['max_score']}")
            st.markdown(f"• **Lowest Score**: {stats['min_score']}")
            st.markdown(f"• **Average Score**: {stats['avg_score']:.1f}")
            st.markdown(f"• **Median Score**: {stats['median_score']}")
    
    # Scoring trends
    st.markdown("---")
    st.markdown("#### 📊 Scoring Trends")
    
    col_trend1, col_trend2 = st.columns(2)
    
    with col_trend1:
        st.markdown("**Score Changes Over Time:**")
        st.info("Chart showing average scores over time would appear here")
        
        # Mock trend data
        trend_data = [
            {"month": "Aug 2025", "avg_score": 42.3},
            {"month": "Sep 2025", "avg_score": 45.1}, 
            {"month": "Oct 2025", "avg_score": 48.7}
        ]
        
        for trend in trend_data:
            st.markdown(f"• **{trend['month']}**: {trend['avg_score']:.1f} avg score")
    
    with col_trend2:
        st.markdown("**Top Scoring Factors:**")
        
        top_factors = [
            {"factor": "Demo Request", "avg_points": 28.5},
            {"factor": "C-Level Title", "avg_points": 23.2},
            {"factor": "Enterprise Company", "avg_points": 19.8}
        ]
        
        for factor in top_factors:
            st.markdown(f"• **{factor['factor']}**: {factor['avg_points']:.1f} avg points")
    
    # Conversion correlation
    st.markdown("---")
    st.markdown("#### 🎯 Score vs Conversion Analysis")
    
    conversion_analysis = get_conversion_analysis()
    
    col_conv1, col_conv2 = st.columns(2)
    
    with col_conv1:
        st.markdown("**Conversion Rates by Score Range:**")
        
        for conv in conversion_analysis['by_score_range']:
            st.markdown(f"• **{conv['range']}**: {conv['conversion_rate']:.1f}% conversion")
    
    with col_conv2:
        st.markdown("**Key Insights:**")
        
        insights = [
            "Hot leads (80+) convert 5.2x better than cold leads",
            "Behavioral scoring is the strongest predictor of conversion", 
            "Demographics account for 35% of successful conversions",
            "Engagement scores correlate with deal size"
        ]
        
        for insight in insights:
            st.markdown(f"• {insight}")

def create_scoring_configuration_tab():
    """Create the scoring configuration tab."""
    
    st.markdown("### 🔧 Scoring Configuration")
    
    # Scoring thresholds
    st.markdown("#### 🎯 Score Thresholds")
    
    col_thresh1, col_thresh2 = st.columns(2)
    
    with col_thresh1:
        hot_threshold = st.number_input("Hot Lead Threshold", min_value=70, max_value=100, value=80)
        warm_min = st.number_input("Warm Lead Min", min_value=30, max_value=79, value=50)
        warm_max = st.number_input("Warm Lead Max", min_value=50, max_value=79, value=79)
        cold_threshold = st.number_input("Cold Lead Threshold", min_value=0, max_value=49, value=49)
    
    with col_thresh2:
        st.markdown("**Current Distribution:**")
        current_stats = get_scoring_statistics()
        
        st.markdown(f"• **Hot Leads**: {current_stats['hot_leads']} (≥{current_stats['hot_threshold']})")
        st.markdown(f"• **Warm Leads**: {current_stats['warm_leads']} ({current_stats['warm_min']}-{current_stats['warm_max']})")
        st.markdown(f"• **Cold Leads**: {current_stats['cold_leads']} (≤{current_stats['cold_threshold']})")
    
    # Scoring factors configuration
    st.markdown("---")
    st.markdown("#### ⚖️ Scoring Factors Configuration")
    
    factors = get_scoring_criteria()
    
    if factors:
        st.markdown("**Adjust scoring weights and maximum points:**")
        
        # Group factors by category
        categories = list(set([factor['category'] for factor in factors]))
        
        for category in categories:
            st.markdown(f"##### 📂 {category.title()} Factors")
            
            category_factors = [f for f in factors if f['category'] == category]
            
            for factor in category_factors:
                col_factor1, col_factor2, col_factor3, col_factor4 = st.columns([3, 2, 2, 1])
                
                with col_factor1:
                    st.markdown(f"**{factor['factor'].replace('_', ' ').title()}**")
                
                with col_factor2:
                    new_max_points = st.number_input(
                        f"Max Points", 
                        min_value=0, 
                        max_value=50, 
                        value=factor['max_points'],
                        key=f"points_{factor['id']}"
                    )
                
                with col_factor3:
                    new_weight = st.number_input(
                        f"Weight", 
                        min_value=0.1, 
                        max_value=3.0, 
                        value=factor['weight'],
                        step=0.1,
                        key=f"weight_{factor['id']}"
                    )
                
                with col_factor4:
                    active = st.checkbox(
                        "Active", 
                        value=bool(factor['is_active']),
                        key=f"active_{factor['id']}"
                    )
    
    # Auto-scoring settings
    st.markdown("---")
    st.markdown("#### 🔄 Auto-Scoring Settings")
    
    col_auto1, col_auto2 = st.columns(2)
    
    with col_auto1:
        auto_recalculate = st.checkbox("Auto-recalculate scores", value=True)
        
        if auto_recalculate:
            recalc_frequency = st.selectbox(
                "Recalculation Frequency",
                ["Daily", "Weekly", "On data change", "Manual only"]
            )
        
        score_notifications = st.checkbox("Score change notifications", value=True)
    
    with col_auto2:
        if score_notifications:
            notification_threshold = st.number_input(
                "Notify on score change >", 
                min_value=5, 
                max_value=50, 
                value=15
            )
            
            notification_recipients = st.multiselect(
                "Notification Recipients",
                ["Sales Manager", "Account Owner", "Marketing Team"]
            )
    
    # Save configuration
    if st.button("💾 Save Configuration", use_container_width=True):
        create_sales_alert("Scoring configuration saved successfully!", "success")

# Database helper functions

def get_scoring_statistics() -> Dict:
    """Get scoring statistics."""
    # Mock data - in real app would query database
    return {
        'hot_leads': 12,
        'warm_leads': 28,
        'cold_leads': 35,
        'avg_score': 52.3,
        'max_score': 100,
        'hot_threshold': 80,
        'warm_min': 50,
        'warm_max': 79,
        'cold_threshold': 49
    }

def get_scored_prospects(score_filter: str, sort_by: str) -> List[Dict]:
    """Get prospects with their scores."""
    # Mock data - in real app would query database with joins
    return [
        {
            'id': 1,
            'name': 'John Smith',
            'company': 'TechCorp Inc.',
            'industry': 'Technology',
            'title': 'CTO',
            'email': 'john.smith@techcorp.com',
            'total_score': 85,
            'demographic_score': 30,
            'behavioral_score': 35,
            'engagement_score': 20,
            'score_breakdown': '{"demographic": 30, "behavioral": 35, "engagement": 20}',
            'calculated_at': '2025-10-23T10:30:00'
        },
        {
            'id': 2,
            'name': 'Sarah Johnson',
            'company': 'Global Systems',
            'industry': 'Finance',
            'title': 'VP Technology',
            'email': 'sarah.j@globalsys.com',
            'total_score': 72,
            'demographic_score': 25,
            'behavioral_score': 28,
            'engagement_score': 19,
            'score_breakdown': '{"demographic": 25, "behavioral": 28, "engagement": 19}',
            'calculated_at': '2025-10-23T09:15:00'
        },
        {
            'id': 3,
            'name': 'Mike Chen',
            'company': 'StartupXYZ',
            'industry': 'Technology',
            'title': 'Founder',
            'email': 'mike@startupxyz.com',
            'total_score': 45,
            'demographic_score': 15,
            'behavioral_score': 18,
            'engagement_score': 12,
            'score_breakdown': '{"demographic": 15, "behavioral": 18, "engagement": 12}',
            'calculated_at': '2025-10-23T08:45:00'
        }
    ]

def get_score_color(score: int) -> str:
    """Get color for score visualization."""
    if score >= 80:
        return "#10b981"  # Green for hot
    elif score >= 50:
        return "#f59e0b"  # Orange for warm  
    else:
        return "#6b7280"  # Gray for cold

def get_lead_temperature(score: int) -> str:
    """Get lead temperature based on score."""
    if score >= 80:
        return "🔥 Hot Lead"
    elif score >= 50:
        return "🌟 Warm Lead"
    else:
        return "❄️ Cold Lead"

def recalculate_all_scores():
    """Recalculate scores for all prospects."""
    # In real app, would run scoring algorithm for all prospects
    pass

def recalculate_prospect_score(prospect_id: int):
    """Recalculate score for a specific prospect."""
    # In real app, would run scoring algorithm for one prospect
    pass

def show_scoring_history_modal(prospect_id: int):
    """Show scoring history for a prospect."""
    st.markdown("---")
    st.markdown("#### 📊 Scoring History")
    
    # Mock history data
    history = [
        {"date": "2025-10-23", "score": 85, "change": "+5", "reason": "Demo request submitted"},
        {"date": "2025-10-20", "score": 80, "change": "+15", "reason": "Pricing page visit"},
        {"date": "2025-10-18", "score": 65, "change": "+10", "reason": "Email engagement increased"}
    ]
    
    for entry in history:
        change_color = "green" if entry['change'].startswith('+') else "red" if entry['change'].startswith('-') else "gray"
        
        st.markdown(f"""
        <div style="background: white; padding: 10px; border-radius: 8px; margin: 5px 0; border-left: 4px solid {change_color};">
            <strong>{entry['date']}</strong> - Score: {entry['score']} ({entry['change']})<br>
            <small>{entry['reason']}</small>
        </div>
        """, unsafe_allow_html=True)
    
    if st.button("❌ Close History"):
        if "view_scoring_history_id" in st.session_state:
            del st.session_state.view_scoring_history_id
        st.rerun()

def get_rules_statistics() -> Dict:
    """Get rules statistics."""
    return {
        'active_rules': 15,
        'total_rules': 18,
        'categories': 5,
        'avg_points': 12.3
    }

def get_scoring_rules() -> List[Dict]:
    """Get all scoring rules."""
    # Mock data - in real app would query database
    return [
        {
            'id': 1,
            'rule_name': 'C-Level Executive',
            'category': 'demographic',
            'rule_type': 'conditional',
            'conditions': '[{"field": "title", "operator": "contains", "value": "CEO,CTO,CFO,CMO"}]',
            'points': 25,
            'is_active': True,
            'created_at': '2025-10-20T10:00:00'
        },
        {
            'id': 2,
            'rule_name': 'Demo Request',
            'category': 'behavioral', 
            'rule_type': 'conditional',
            'conditions': '[{"field": "activity_type", "operator": "equals", "value": "demo_request"}]',
            'points': 30,
            'is_active': True,
            'created_at': '2025-10-20T10:05:00'
        }
    ]

def create_scoring_rule(name: str, category: str, rule_type: str, conditions: List[Dict], points: int, is_active: bool) -> bool:
    """Create a new scoring rule."""
    # In real app, would insert into database
    return True

def toggle_rule_status(rule_id: int, is_active: bool):
    """Toggle rule active status."""
    # In real app, would update database
    pass

def delete_scoring_rule(rule_id: int) -> bool:
    """Delete a scoring rule."""
    # In real app, would delete from database
    return True

def get_score_distribution() -> Dict:
    """Get score distribution data."""
    return {
        'total_leads': 75,
        'by_temperature': [
            {'temperature': 'Hot (80+)', 'count': 12},
            {'temperature': 'Warm (50-79)', 'count': 28},
            {'temperature': 'Cold (0-49)', 'count': 35}
        ],
        'statistics': {
            'max_score': 95,
            'min_score': 18,
            'avg_score': 52.3,
            'median_score': 54
        }
    }

def get_conversion_analysis() -> Dict:
    """Get conversion analysis data."""
    return {
        'by_score_range': [
            {'range': 'Hot (80+)', 'conversion_rate': 45.2},
            {'range': 'Warm (50-79)', 'conversion_rate': 18.7},
            {'range': 'Cold (0-49)', 'conversion_rate': 8.6}
        ]
    }

def get_scoring_criteria() -> List[Dict]:
    """Get scoring criteria configuration."""
    return [
        {
            'id': 1,
            'category': 'demographic',
            'factor': 'job_title',
            'max_points': 15,
            'weight': 1.3,
            'is_active': 1
        },
        {
            'id': 2,
            'category': 'behavioral',
            'factor': 'demo_request',
            'max_points': 30,
            'weight': 2.0,
            'is_active': 1
        }
    ]

if __name__ == "__main__":
    create_lead_scoring_interface()