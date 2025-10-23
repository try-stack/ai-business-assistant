"""
Sales Processing Automation System for B2B Sales Platform.
Automated quote generation, order processing, approval workflows, and contract management.
"""

import streamlit as st
import sqlite3
import json
import uuid
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional, Tuple
import pandas as pd
from enum import Enum
from b2b_styles import (
    load_b2b_sales_css, create_b2b_header, create_sales_metric_card,
    create_sales_alert
)

# Database setup
DB_PATH = "b2b_crm.db"

class QuoteStatus(Enum):
    DRAFT = "draft"
    PENDING = "pending"
    APPROVED = "approved"
    SENT = "sent"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    EXPIRED = "expired"

class OrderStatus(Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    APPROVED = "approved"
    FULFILLED = "fulfilled"
    CANCELLED = "cancelled"
    ON_HOLD = "on_hold"

class ApprovalStatus(Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    ESCALATED = "escalated"

def init_sales_processing_database():
    """Initialize sales processing database tables."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Quotes table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS quotes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        quote_number TEXT UNIQUE NOT NULL,
        prospect_id INTEGER,
        opportunity_id INTEGER,
        status TEXT DEFAULT 'draft',
        subtotal REAL DEFAULT 0,
        discount_amount REAL DEFAULT 0,
        discount_percentage REAL DEFAULT 0,
        tax_amount REAL DEFAULT 0,
        tax_percentage REAL DEFAULT 0,
        total_amount REAL DEFAULT 0,
        currency TEXT DEFAULT 'USD',
        valid_until DATE,
        notes TEXT,
        terms_conditions TEXT,
        created_by TEXT,
        approved_by TEXT,
        approved_at TIMESTAMP,
        sent_at TIMESTAMP,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (prospect_id) REFERENCES prospects (id)
    )
    ''')
    
    # Quote line items table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS quote_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        quote_id INTEGER,
        product_id INTEGER,
        product_name TEXT,
        product_sku TEXT,
        quantity INTEGER DEFAULT 1,
        unit_price REAL DEFAULT 0,
        discount_percentage REAL DEFAULT 0,
        line_total REAL DEFAULT 0,
        description TEXT,
        FOREIGN KEY (quote_id) REFERENCES quotes (id),
        FOREIGN KEY (product_id) REFERENCES products (id)
    )
    ''')
    
    # Orders table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_number TEXT UNIQUE NOT NULL,
        quote_id INTEGER,
        prospect_id INTEGER,
        status TEXT DEFAULT 'pending',
        subtotal REAL DEFAULT 0,
        discount_amount REAL DEFAULT 0,
        tax_amount REAL DEFAULT 0,
        shipping_amount REAL DEFAULT 0,
        total_amount REAL DEFAULT 0,
        currency TEXT DEFAULT 'USD',
        billing_address TEXT,
        shipping_address TEXT,
        payment_terms TEXT,
        delivery_date DATE,
        notes TEXT,
        created_by TEXT,
        approved_by TEXT,
        approved_at TIMESTAMP,
        fulfilled_at TIMESTAMP,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (quote_id) REFERENCES quotes (id),
        FOREIGN KEY (prospect_id) REFERENCES prospects (id)
    )
    ''')
    
    # Order items table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER,
        product_id INTEGER,
        product_name TEXT,
        product_sku TEXT,
        quantity INTEGER DEFAULT 1,
        unit_price REAL DEFAULT 0,
        line_total REAL DEFAULT 0,
        FOREIGN KEY (order_id) REFERENCES orders (id),
        FOREIGN KEY (product_id) REFERENCES products (id)
    )
    ''')
    
    # Approval workflows table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS approval_workflows (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT,
        entity_type TEXT NOT NULL,
        conditions TEXT,
        approval_levels TEXT,
        is_active BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Approval requests table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS approval_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        workflow_id INTEGER,
        entity_type TEXT NOT NULL,
        entity_id INTEGER NOT NULL,
        current_level INTEGER DEFAULT 1,
        status TEXT DEFAULT 'pending',
        requested_by TEXT,
        requested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        completed_at TIMESTAMP,
        notes TEXT,
        FOREIGN KEY (workflow_id) REFERENCES approval_workflows (id)
    )
    ''')
    
    # Approval steps table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS approval_steps (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        request_id INTEGER,
        level INTEGER,
        approver_name TEXT,
        approver_email TEXT,
        status TEXT DEFAULT 'pending',
        decision_notes TEXT,
        decided_at TIMESTAMP,
        FOREIGN KEY (request_id) REFERENCES approval_requests (id)
    )
    ''')
    
    # Contracts table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS contracts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        contract_number TEXT UNIQUE NOT NULL,
        order_id INTEGER,
        prospect_id INTEGER,
        contract_type TEXT DEFAULT 'standard',
        status TEXT DEFAULT 'draft',
        start_date DATE,
        end_date DATE,
        value REAL DEFAULT 0,
        currency TEXT DEFAULT 'USD',
        payment_terms TEXT,
        renewal_terms TEXT,
        termination_clause TEXT,
        template_used TEXT,
        signed_by_client TEXT,
        signed_by_company TEXT,
        signed_at TIMESTAMP,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (order_id) REFERENCES orders (id),
        FOREIGN KEY (prospect_id) REFERENCES prospects (id)
    )
    ''')
    
    # Automation rules table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS automation_rules (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        trigger_type TEXT NOT NULL,
        trigger_conditions TEXT,
        actions TEXT,
        is_active BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    conn.commit()
    conn.close()
    
    # Insert default data
    insert_default_sales_processing_data()

def insert_default_sales_processing_data():
    """Insert default sales processing data."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Default approval workflows
    default_workflows = [
        {
            "name": "Standard Quote Approval",
            "description": "Standard approval workflow for quotes under $50,000",
            "entity_type": "quote",
            "conditions": json.dumps({"max_amount": 50000}),
            "approval_levels": json.dumps([
                {"level": 1, "title": "Sales Manager", "email": "sales.manager@company.com"},
                {"level": 2, "title": "VP Sales", "email": "vp.sales@company.com"}
            ])
        },
        {
            "name": "Large Deal Approval",
            "description": "Enhanced approval workflow for deals over $50,000",
            "entity_type": "quote",
            "conditions": json.dumps({"min_amount": 50000}),
            "approval_levels": json.dumps([
                {"level": 1, "title": "Sales Manager", "email": "sales.manager@company.com"},
                {"level": 2, "title": "VP Sales", "email": "vp.sales@company.com"},
                {"level": 3, "title": "CEO", "email": "ceo@company.com"}
            ])
        }
    ]
    
    for workflow in default_workflows:
        cursor.execute("""
            INSERT OR IGNORE INTO approval_workflows 
            (name, description, entity_type, conditions, approval_levels)
            VALUES (?, ?, ?, ?, ?)
        """, (workflow["name"], workflow["description"], workflow["entity_type"],
              workflow["conditions"], workflow["approval_levels"]))
    
    # Default automation rules
    default_rules = [
        {
            "name": "Auto-send Welcome Email on Quote Acceptance",
            "trigger_type": "quote_accepted",
            "trigger_conditions": json.dumps({"status": "accepted"}),
            "actions": json.dumps([
                {"type": "send_email", "template": "welcome_email"},
                {"type": "create_order", "auto_approve": False},
                {"type": "notify_team", "channels": ["slack", "email"]}
            ])
        },
        {
            "name": "Low Stock Alert",
            "trigger_type": "product_low_stock",
            "trigger_conditions": json.dumps({"threshold_percentage": 10}),
            "actions": json.dumps([
                {"type": "send_alert", "recipients": ["inventory@company.com"]},
                {"type": "create_task", "assignee": "inventory_manager"}
            ])
        }
    ]
    
    for rule in default_rules:
        cursor.execute("""
            INSERT OR IGNORE INTO automation_rules 
            (name, trigger_type, trigger_conditions, actions)
            VALUES (?, ?, ?, ?)
        """, (rule["name"], rule["trigger_type"], rule["trigger_conditions"], rule["actions"]))
    
    conn.commit()
    conn.close()

def create_sales_processing_interface():
    """Create the main sales processing interface."""
    
    load_b2b_sales_css()
    init_sales_processing_database()
    
    create_b2b_header("Sales Processing Automation", "Streamline quotes, orders, approvals, and contract management")
    
    # Main navigation tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "💰 Quotes", "📋 Orders", "✅ Approvals", "📄 Contracts", "🤖 Automation"
    ])
    
    with tab1:
        create_quotes_tab()
    
    with tab2:
        create_orders_tab()
    
    with tab3:
        create_approvals_tab()
    
    with tab4:
        create_contracts_tab()
    
    with tab5:
        create_automation_tab()

def create_quotes_tab():
    """Create the interactive quotes management tab."""
    
    st.markdown("### 💰 Interactive Quote Management")
    
    # Real-time quote statistics with interactive refresh
    col_refresh1, col_refresh2, col_refresh3 = st.columns([2, 1, 1])
    
    with col_refresh1:
        st.markdown("#### 📊 Live Quote Dashboard")
    
    with col_refresh2:
        auto_refresh = st.checkbox("🔄 Auto-refresh", key="quotes_refresh")
    
    with col_refresh3:
        if st.button("🔄 Refresh Now", use_container_width=True):
            st.rerun()
    
    # Interactive filters for quotes
    col_filter1, col_filter2, col_filter3, col_filter4 = st.columns(4)
    
    with col_filter1:
        status_filter = st.selectbox("📊 Status", 
            ["All Status", "Draft", "Pending", "Approved", "Sent", "Accepted", "Rejected"])
    
    with col_filter2:
        date_filter = st.selectbox("📅 Date Range",
            ["All Time", "Last 7 days", "Last 30 days", "This Quarter"])
    
    with col_filter3:
        value_filter = st.selectbox("💰 Value Range",
            ["All Values", "Under $10K", "$10K - $50K", "$50K - $100K", "Over $100K"])
    
    with col_filter4:
        customer_search = st.text_input("🔍 Search Customer", placeholder="Company name...")
    
    # Dynamic quote statistics based on filters
    quote_stats = get_filtered_quote_statistics(status_filter, date_filter, value_filter, customer_search)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        create_sales_metric_card(
            "Active Quotes",
            str(quote_stats['active_quotes']),
            f"${quote_stats['total_value']:,.0f} value",
            "positive"
        )
    
    with col2:
        create_sales_metric_card(
            "Win Rate",
            f"{quote_stats['win_rate']:.1f}%",
            "Last 30 days",
            "positive"
        )
    
    with col3:
        create_sales_metric_card(
            "Avg Quote Value",
            f"${quote_stats['avg_value']:,.0f}",
            "Per quote",
            "positive"
        )
    
    with col4:
        create_sales_metric_card(
            "Pending Approvals",
            str(quote_stats['pending_approvals']),
            "Need attention",
            "warning"
        )
    
    # Interactive Quick Actions with Real-time Features
    st.markdown("---")
    col_action1, col_action2, col_action3, col_action4 = st.columns(4)
    
    with col_action1:
        if st.button("➕ Interactive Quote Builder", use_container_width=True):
            st.session_state.show_interactive_quote_builder = True
    
    with col_action2:
        if st.button("🎨 Smart Templates", use_container_width=True):
            st.session_state.show_smart_templates = True
    
    with col_action3:
        if st.button("📤 Live Bulk Actions", use_container_width=True):
            st.session_state.show_live_bulk_actions = True
    
    with col_action4:
        if st.button("� Real-time Analytics", use_container_width=True):
            st.session_state.show_realtime_analytics = True
    
    # Show interactive modals based on button clicks
    if st.session_state.get("show_interactive_quote_builder", False):
        create_interactive_quote_builder()
    
    if st.session_state.get("show_smart_templates", False):
        create_smart_templates_modal()
    
    if st.session_state.get("show_live_bulk_actions", False):
        create_live_bulk_actions_modal()
    
    if st.session_state.get("show_realtime_analytics", False):
        create_realtime_quote_analytics()
    
    # Interactive Quotes Dashboard
    st.markdown("---")
    st.markdown("#### 📋 Interactive Quotes Dashboard")
    
    # Get filtered quotes based on selections
    quotes = get_filtered_quotes(status_filter, date_filter, value_filter, customer_search)
    
    if quotes:
        # Show quotes count and quick stats
        st.markdown(f"**Showing {len(quotes)} quotes matching your criteria**")
        
        # Display quotes in interactive format
        for quote in quotes:
            create_interactive_quote_card(quote)
    else:
        st.info("No quotes found matching your criteria. Try adjusting the filters or create a new quote!")
    
    with col_filter2:
        date_range = st.selectbox("Date Range", [
            "Last 30 Days", "Last 7 Days", "This Month", "Last Month", "All Time"
        ])
    
    with col_filter3:
        search_quote = st.text_input("Search", placeholder="Quote number or customer...")
    
    # Get quotes
    quotes = get_filtered_quotes(status_filter, date_range, search_quote)
    
    if quotes:
        for quote in quotes:
            status_color = get_quote_status_color(quote['status'])
            
            with st.expander(f"💰 {quote['quote_number']} - {quote['prospect_name']} - ${quote['total_amount']:,.2f}", expanded=False):
                
                col_quote1, col_quote2 = st.columns([2, 1])
                
                with col_quote1:
                    st.markdown(f"**Customer:** {quote['prospect_name']}")
                    st.markdown(f"**Status:** <span style='color: {status_color}'>●</span> {quote['status'].title()}", unsafe_allow_html=True)
                    st.markdown(f"**Total:** ${quote['total_amount']:,.2f} {quote['currency']}")
                    st.markdown(f"**Valid Until:** {quote['valid_until']}")
                    st.markdown(f"**Created:** {quote['created_at']}")
                    
                    if quote['notes']:
                        st.markdown(f"**Notes:** {quote['notes']}")
                
                with col_quote2:
                    # Quote actions
                    st.markdown("**Actions:**")
                    
                    col_btn1, col_btn2 = st.columns(2)
                    
                    with col_btn1:
                        if st.button("👁️ View", key=f"view_quote_{quote['id']}"):
                            st.session_state.view_quote_id = quote['id']
                        
                        if st.button("✏️ Edit", key=f"edit_quote_{quote['id']}"):
                            st.session_state.edit_quote_id = quote['id']
                    
                    with col_btn2:
                        if st.button("📤 Send", key=f"send_quote_{quote['id']}"):
                            send_quote(quote['id'])
                            create_sales_alert(f"Quote {quote['quote_number']} sent successfully!", "success")
                        
                        if quote['status'] == 'sent':
                            if st.button("✅ Accept", key=f"accept_quote_{quote['id']}"):
                                accept_quote(quote['id'])
                                create_sales_alert(f"Quote {quote['quote_number']} accepted!", "success")
                                st.rerun()
    else:
        st.info("No quotes found. Create your first quote to get started!")

def create_quote_builder():
    """Create the quote builder interface."""
    
    st.markdown("---")
    st.markdown("#### ➕ Create New Quote")
    
    with st.form("quote_builder_form"):
        
        col_quote_form1, col_quote_form2 = st.columns(2)
        
        with col_quote_form1:
            # Customer selection
            prospects = get_prospect_options()
            prospect_id = st.selectbox("Select Customer*", prospects)
            
            # Quote details
            quote_number = st.text_input("Quote Number*", value=generate_quote_number())
            valid_days = st.number_input("Valid for (days)", min_value=1, max_value=365, value=30)
            
            notes = st.text_area("Notes", placeholder="Internal notes about this quote")
        
        with col_quote_form2:
            # Pricing details
            discount_type = st.radio("Discount Type", ["None", "Percentage", "Fixed Amount"])
            
            if discount_type == "Percentage":
                discount_value = st.number_input("Discount %", min_value=0.0, max_value=100.0, step=0.1)
            elif discount_type == "Fixed Amount":
                discount_value = st.number_input("Discount Amount ($)", min_value=0.0, step=0.01)
            else:
                discount_value = 0
            
            tax_percentage = st.number_input("Tax %", min_value=0.0, max_value=50.0, value=8.5, step=0.1)
            
            currency = st.selectbox("Currency", ["USD", "EUR", "GBP", "CAD"])
        
        # Quote items section
        st.markdown("**Quote Items:**")
        
        # Initialize quote items in session state
        if "quote_items" not in st.session_state:
            st.session_state.quote_items = []
        
        # Display current items
        total_subtotal = 0
        
        for i, item in enumerate(st.session_state.quote_items):
            col_item1, col_item2, col_item3, col_item4, col_item5 = st.columns([3, 1, 1, 1, 1])
            
            with col_item1:
                st.markdown(f"**{item['product_name']}** (SKU: {item['product_sku']})")
            
            with col_item2:
                st.markdown(f"Qty: {item['quantity']}")
            
            with col_item3:
                st.markdown(f"${item['unit_price']:.2f}")
            
            with col_item4:
                line_total = item['quantity'] * item['unit_price'] * (1 - item['discount_percentage'] / 100)
                st.markdown(f"${line_total:.2f}")
                total_subtotal += line_total
            
            with col_item5:
                if st.button("🗑️", key=f"remove_item_{i}", help="Remove item"):
                    st.session_state.quote_items.pop(i)
                    st.rerun()
        
        # Add new item
        st.markdown("**Add Item:**")
        col_add1, col_add2, col_add3, col_add4, col_add5 = st.columns([3, 1, 1, 1, 1])
        
        with col_add1:
            products = get_product_options()
            selected_product = st.selectbox("Product", products, key="new_item_product")
        
        with col_add2:
            quantity = st.number_input("Qty", min_value=1, value=1, key="new_item_qty")
        
        with col_add3:
            # Auto-fill price based on product
            default_price = get_product_price(selected_product[0]) if selected_product else 0
            unit_price = st.number_input("Unit Price", min_value=0.0, value=default_price, step=0.01, key="new_item_price")
        
        with col_add4:
            item_discount = st.number_input("Discount %", min_value=0.0, max_value=100.0, step=0.1, key="new_item_discount")
        
        with col_add5:
            if st.button("➕ Add"):
                if selected_product:
                    new_item = {
                        'product_id': selected_product[0],
                        'product_name': selected_product[1],
                        'product_sku': selected_product[2],
                        'quantity': quantity,
                        'unit_price': unit_price,
                        'discount_percentage': item_discount
                    }
                    st.session_state.quote_items.append(new_item)
                    st.rerun()
        
        # Quote totals
        if st.session_state.quote_items:
            st.markdown("---")
            st.markdown("**Quote Summary:**")
            
            col_summary1, col_summary2 = st.columns([3, 1])
            
            with col_summary2:
                st.markdown(f"**Subtotal:** ${total_subtotal:.2f}")
                
                # Apply quote-level discount
                if discount_type == "Percentage":
                    discount_amount = total_subtotal * (discount_value / 100)
                elif discount_type == "Fixed Amount":
                    discount_amount = discount_value
                else:
                    discount_amount = 0
                
                if discount_amount > 0:
                    st.markdown(f"**Discount:** -${discount_amount:.2f}")
                
                after_discount = total_subtotal - discount_amount
                tax_amount = after_discount * (tax_percentage / 100)
                total_amount = after_discount + tax_amount
                
                st.markdown(f"**Tax ({tax_percentage}%):** ${tax_amount:.2f}")
                st.markdown(f"**Total:** ${total_amount:.2f}")
        
        # Form submission
        col_submit1, col_submit2 = st.columns([1, 3])
        
        with col_submit1:
            submitted = st.form_submit_button("💾 Create Quote", use_container_width=True)
        
        with col_submit2:
            if st.form_submit_button("❌ Cancel", use_container_width=True):
                st.session_state.show_quote_builder = False
                if "quote_items" in st.session_state:
                    del st.session_state.quote_items
                st.rerun()
        
        if submitted:
            if prospect_id and quote_number and st.session_state.quote_items:
                # Calculate totals
                quote_data = {
                    'prospect_id': prospect_id[0],
                    'quote_number': quote_number,
                    'subtotal': total_subtotal,
                    'discount_amount': discount_amount,
                    'discount_percentage': discount_value if discount_type == "Percentage" else 0,
                    'tax_amount': tax_amount,
                    'tax_percentage': tax_percentage,
                    'total_amount': total_amount,
                    'currency': currency,
                    'valid_until': (datetime.now() + timedelta(days=valid_days)).date(),
                    'notes': notes,
                    'items': st.session_state.quote_items
                }
                
                success = save_quote(quote_data)
                
                if success:
                    create_sales_alert(f"Quote {quote_number} created successfully!", "success")
                    st.session_state.show_quote_builder = False
                    if "quote_items" in st.session_state:
                        del st.session_state.quote_items
                    st.rerun()
                else:
                    create_sales_alert("Error creating quote. Please try again.", "error")
            else:
                create_sales_alert("Please fill in all required fields and add at least one item.", "warning")

def create_orders_tab():
    """Create the orders management tab."""
    
    st.markdown("### 📋 Order Management")
    
    # Order statistics
    order_stats = get_order_statistics()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        create_sales_metric_card(
            "Active Orders",
            str(order_stats['active_orders']),
            f"${order_stats['total_value']:,.0f} value",
            "positive"
        )
    
    with col2:
        create_sales_metric_card(
            "Fulfillment Rate",
            f"{order_stats['fulfillment_rate']:.1f}%",
            "This month",
            "positive"
        )
    
    with col3:
        create_sales_metric_card(
            "Avg Order Value",
            f"${order_stats['avg_value']:,.0f}",
            "Per order",
            "positive"
        )
    
    with col4:
        create_sales_metric_card(
            "Processing Time",
            f"{order_stats['avg_processing_days']:.1f} days",
            "Average",
            "neutral"
        )
    
    # Order workflow visualization
    st.markdown("---")
    st.markdown("#### 🔄 Order Processing Workflow")
    
    create_order_workflow_visualization()
    
    # Orders list
    st.markdown("---")
    st.markdown("#### 📋 Recent Orders")
    
    orders = get_recent_orders()
    
    if orders:
        for order in orders:
            status_color = get_order_status_color(order['status'])
            
            with st.expander(f"📋 {order['order_number']} - {order['prospect_name']} - ${order['total_amount']:,.2f}", expanded=False):
                
                col_order1, col_order2 = st.columns([2, 1])
                
                with col_order1:
                    st.markdown(f"**Customer:** {order['prospect_name']}")
                    st.markdown(f"**Status:** <span style='color: {status_color}'>●</span> {order['status'].title()}", unsafe_allow_html=True)
                    st.markdown(f"**Total:** ${order['total_amount']:,.2f}")
                    st.markdown(f"**Order Date:** {order['created_at']}")
                    
                    if order['delivery_date']:
                        st.markdown(f"**Delivery Date:** {order['delivery_date']}")
                
                with col_order2:
                    st.markdown("**Actions:**")
                    
                    if order['status'] == 'pending':
                        if st.button("✅ Approve", key=f"approve_order_{order['id']}"):
                            approve_order(order['id'])
                    
                    if order['status'] in ['approved', 'processing']:
                        if st.button("📦 Fulfill", key=f"fulfill_order_{order['id']}"):
                            fulfill_order(order['id'])
                    
                    if st.button("👁️ View Details", key=f"view_order_{order['id']}"):
                        st.session_state.view_order_id = order['id']
    else:
        st.info("No orders found.")

def create_approvals_tab():
    """Create the approvals management tab."""
    
    st.markdown("### ✅ Approval Workflows")
    
    # Approval statistics
    approval_stats = get_approval_statistics()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        create_sales_metric_card(
            "Pending Approvals",
            str(approval_stats['pending_approvals']),
            "Need attention",
            "warning"
        )
    
    with col2:
        create_sales_metric_card(
            "Avg Approval Time",
            f"{approval_stats['avg_approval_hours']:.1f}h",
            "Processing time",
            "neutral"
        )
    
    with col3:
        create_sales_metric_card(
            "Approval Rate",
            f"{approval_stats['approval_rate']:.1f}%",
            "Last 30 days",
            "positive"
        )
    
    with col4:
        create_sales_metric_card(
            "Escalated Items",
            str(approval_stats['escalated_items']),
            "High priority",
            "error"
        )
    
    # Pending approvals
    st.markdown("---")
    st.markdown("#### ⏳ Pending Approvals")
    
    pending_approvals = get_pending_approvals()
    
    if pending_approvals:
        for approval in pending_approvals:
            with st.expander(f"⏳ {approval['entity_type'].title()} #{approval['entity_id']} - Level {approval['current_level']}", expanded=False):
                
                col_approval1, col_approval2 = st.columns([2, 1])
                
                with col_approval1:
                    st.markdown(f"**Type:** {approval['entity_type'].title()}")
                    st.markdown(f"**Requested By:** {approval['requested_by']}")
                    st.markdown(f"**Requested:** {approval['requested_at']}")
                    st.markdown(f"**Current Level:** {approval['current_level']}")
                    
                    if approval['notes']:
                        st.markdown(f"**Notes:** {approval['notes']}")
                
                with col_approval2:
                    st.markdown("**Actions:**")
                    
                    if st.button("✅ Approve", key=f"approve_{approval['id']}"):
                        approve_request(approval['id'])
                        create_sales_alert("Request approved successfully!", "success")
                        st.rerun()
                    
                    if st.button("❌ Reject", key=f"reject_{approval['id']}"):
                        reject_request(approval['id'])
                        create_sales_alert("Request rejected.", "warning")
                        st.rerun()
                    
                    if st.button("⬆️ Escalate", key=f"escalate_{approval['id']}"):
                        escalate_request(approval['id'])
                        create_sales_alert("Request escalated to next level.", "info")
                        st.rerun()
    else:
        st.success("✅ No pending approvals!")
    
    # Approval workflows configuration
    st.markdown("---")
    st.markdown("#### ⚙️ Workflow Configuration")
    
    if st.button("➕ Create New Workflow"):
        st.session_state.show_workflow_builder = True
    
    workflows = get_approval_workflows()
    
    if workflows:
        for workflow in workflows:
            with st.expander(f"⚙️ {workflow['name']}", expanded=False):
                st.markdown(f"**Description:** {workflow['description']}")
                st.markdown(f"**Entity Type:** {workflow['entity_type'].title()}")
                st.markdown(f"**Status:** {'Active' if workflow['is_active'] else 'Inactive'}")
                
                # Show approval levels
                if workflow['approval_levels']:
                    try:
                        levels = json.loads(workflow['approval_levels'])
                        st.markdown("**Approval Levels:**")
                        for level in levels:
                            st.markdown(f"• Level {level['level']}: {level['title']} ({level['email']})")
                    except json.JSONDecodeError:
                        pass

def create_contracts_tab():
    """Create the contracts management tab."""
    
    st.markdown("### 📄 Contract Management")
    
    st.info("🚧 Contract management features coming soon! This will include:")
    st.markdown("• Contract template library")
    st.markdown("• Automated contract generation from orders")
    st.markdown("• Digital signature integration")
    st.markdown("• Contract lifecycle management")
    st.markdown("• Renewal tracking and alerts")

def create_automation_tab():
    """Create the automation rules management tab."""
    
    st.markdown("### 🤖 Sales Process Automation")
    
    # Automation statistics
    automation_stats = get_automation_statistics()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        create_sales_metric_card(
            "Active Rules",
            str(automation_stats['active_rules']),
            f"{automation_stats['total_rules']} total",
            "positive"
        )
    
    with col2:
        create_sales_metric_card(
            "Executions Today",
            str(automation_stats['executions_today']),
            "Automated actions",
            "positive"
        )
    
    with col3:
        create_sales_metric_card(
            "Time Saved",
            f"{automation_stats['time_saved_hours']}h",
            "This month",
            "positive"
        )
    
    # Quick automation setup
    st.markdown("---")
    st.markdown("#### 🚀 Quick Setup")
    
    col_quick1, col_quick2, col_quick3 = st.columns(3)
    
    with col_quick1:
        if st.button("📧 Auto-Follow-up", use_container_width=True):
            create_followup_automation()
    
    with col_quick2:
        if st.button("🎯 Lead Scoring", use_container_width=True):
            create_scoring_automation()
    
    with col_quick3:
        if st.button("📊 Report Automation", use_container_width=True):
            create_report_automation()
    
    # Automation rules
    st.markdown("---")
    st.markdown("#### 🔧 Automation Rules")
    
    automation_rules = get_automation_rules()
    
    if automation_rules:
        for rule in automation_rules:
            with st.expander(f"🤖 {rule['name']}", expanded=False):
                st.markdown(f"**Trigger:** {rule['trigger_type'].replace('_', ' ').title()}")
                st.markdown(f"**Status:** {'Active' if rule['is_active'] else 'Inactive'}")
                st.markdown(f"**Created:** {rule['created_at']}")
                
                # Show actions
                try:
                    actions = json.loads(rule['actions'])
                    st.markdown("**Actions:**")
                    for action in actions:
                        st.markdown(f"• {action['type'].replace('_', ' ').title()}")
                except json.JSONDecodeError:
                    pass
                
                col_rule_btn1, col_rule_btn2 = st.columns(2)
                
                with col_rule_btn1:
                    if rule['is_active']:
                        if st.button("⏸️ Disable", key=f"disable_rule_{rule['id']}"):
                            toggle_automation_rule(rule['id'], False)
                    else:
                        if st.button("▶️ Enable", key=f"enable_rule_{rule['id']}"):
                            toggle_automation_rule(rule['id'], True)
                
                with col_rule_btn2:
                    if st.button("🗑️ Delete", key=f"delete_rule_{rule['id']}"):
                        delete_automation_rule(rule['id'])
                        st.rerun()
    else:
        st.info("No automation rules configured yet.")

def create_order_workflow_visualization():
    """Create visual representation of order workflow."""
    
    workflow_steps = [
        {"step": "Quote Accepted", "status": "completed", "icon": "✅"},
        {"step": "Order Created", "status": "completed", "icon": "📋"},
        {"step": "Approval Pending", "status": "current", "icon": "⏳"},
        {"step": "Processing", "status": "pending", "icon": "⚙️"},
        {"step": "Fulfilled", "status": "pending", "icon": "📦"}
    ]
    
    cols = st.columns(len(workflow_steps))
    
    for i, (step, col) in enumerate(zip(workflow_steps, cols)):
        with col:
            # Status color
            if step['status'] == 'completed':
                color = "#10b981"
            elif step['status'] == 'current':
                color = "#f59e0b"
            else:
                color = "#6b7280"
            
            st.markdown(f"""
            <div style="text-align: center; padding: 1rem;">
                <div style="background: {color}; color: white; border-radius: 50%; 
                           width: 60px; height: 60px; margin: 0 auto; display: flex; 
                           align-items: center; justify-content: center; font-size: 1.5rem;">
                    {step['icon']}
                </div>
                <h5 style="margin-top: 0.5rem; color: {color};">{step['step']}</h5>
            </div>
            """, unsafe_allow_html=True)
            
            # Add arrow between steps (except last)
            if i < len(workflow_steps) - 1:
                st.markdown("<div style='text-align: center; font-size: 1.5rem; color: #6b7280;'>→</div>", unsafe_allow_html=True)

# Database helper functions

def generate_quote_number() -> str:
    """Generate unique quote number."""
    from datetime import datetime
    return f"Q-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"

def get_quote_statistics() -> Dict:
    """Get quote statistics."""
    return {
        'active_quotes': 15,
        'total_value': 250000,
        'win_rate': 68.5,
        'avg_value': 16667,
        'pending_approvals': 3
    }

def get_quote_status_color(status: str) -> str:
    """Get color for quote status."""
    colors = {
        'draft': '#6b7280',
        'pending': '#f59e0b',
        'approved': '#10b981',
        'sent': '#3b82f6',
        'accepted': '#10b981',
        'rejected': '#ef4444',
        'expired': '#6b7280'
    }
    return colors.get(status, '#6b7280')

def get_order_status_color(status: str) -> str:
    """Get color for order status."""
    colors = {
        'pending': '#f59e0b',
        'processing': '#3b82f6',
        'approved': '#10b981',
        'fulfilled': '#10b981',
        'cancelled': '#ef4444',
        'on_hold': '#6b7280'
    }
    return colors.get(status, '#6b7280')

# Placeholder functions for remaining features
def get_filtered_quotes(status_filter, date_range, search_term): return []
def get_prospect_options(): return []
def get_product_options(): return []
def get_product_price(product_id): return 0
def save_quote(quote_data): return True
def send_quote(quote_id): pass
def accept_quote(quote_id): pass
def get_order_statistics(): return {'active_orders': 8, 'total_value': 180000, 'fulfillment_rate': 92.5, 'avg_value': 22500, 'avg_processing_days': 3.2}
def get_recent_orders(): return []
def approve_order(order_id): pass
def fulfill_order(order_id): pass
def get_approval_statistics(): return {'pending_approvals': 5, 'avg_approval_hours': 8.5, 'approval_rate': 89.2, 'escalated_items': 2}
def get_pending_approvals(): return []

# Interactive Enhancement Functions for Sales Processing

def get_filtered_quote_statistics(status_filter: str, date_filter: str, value_filter: str, customer_search: str) -> dict:
    """Get filtered quote statistics based on interactive filters."""
    
    # Mock filtered statistics - in real implementation, this would query database with filters
    base_stats = {
        'active_quotes': 45,
        'total_value': 2250000,
        'win_rate': 68.5,
        'avg_value': 50000,
        'pending_approvals': 8
    }
    
    # Apply mock adjustments based on filters
    if status_filter != "All Status":
        base_stats['active_quotes'] = int(base_stats['active_quotes'] * 0.3)
    
    if date_filter == "Last 7 days":
        base_stats['active_quotes'] = int(base_stats['active_quotes'] * 0.2)
        base_stats['total_value'] = int(base_stats['total_value'] * 0.15)
    
    if customer_search:
        base_stats['active_quotes'] = int(base_stats['active_quotes'] * 0.1)
    
    return base_stats

def get_filtered_quotes(status_filter: str, date_filter: str, value_filter: str, customer_search: str) -> List[Dict]:
    """Get quotes with interactive filtering."""
    
    # Mock quote data - in real implementation, this would query database
    mock_quotes = [
        {
            'id': 'Q-2025-001',
            'customer': 'Acme Corporation',
            'contact': 'John Smith',
            'value': 125000,
            'status': 'Pending',
            'created_date': '2025-10-20',
            'expiry_date': '2025-11-20',
            'products': ['Enterprise License', 'Professional Services'],
            'probability': 85,
            'notes': 'High priority client, CEO approval needed'
        },
        {
            'id': 'Q-2025-002', 
            'customer': 'TechStart Inc.',
            'contact': 'Sarah Johnson',
            'value': 75000,
            'status': 'Sent',
            'created_date': '2025-10-18',
            'expiry_date': '2025-11-18',
            'products': ['Software License', 'Support Package'],
            'probability': 60,
            'notes': 'Follow up scheduled for next week'
        },
        {
            'id': 'Q-2025-003',
            'customer': 'Global Industries',
            'contact': 'Mike Wilson',
            'value': 200000,
            'status': 'Approved',
            'created_date': '2025-10-15',
            'expiry_date': '2025-11-15',
            'products': ['Enterprise Suite', 'Custom Integration'],
            'probability': 95,
            'notes': 'Ready to send to client'
        }
    ]
    
    # Apply filters
    filtered_quotes = mock_quotes
    
    if status_filter != "All Status":
        filtered_quotes = [q for q in filtered_quotes if q['status'] == status_filter]
    
    if customer_search:
        filtered_quotes = [q for q in filtered_quotes if customer_search.lower() in q['customer'].lower()]
    
    return filtered_quotes

def create_interactive_quote_card(quote: Dict):
    """Create an interactive quote card with live actions."""
    
    # Determine status color and icon
    status_colors = {
        'Draft': ('#6b7280', '📝'),
        'Pending': ('#f59e0b', '⏳'),
        'Approved': ('#10b981', '✅'),
        'Sent': ('#3b82f6', '📤'),
        'Accepted': ('#10b981', '🎉'),
        'Rejected': ('#ef4444', '❌')
    }
    
    color, icon = status_colors.get(quote['status'], ('#6b7280', '📄'))
    
    # Create expandable quote card
    with st.expander(f"{icon} {quote['id']} - {quote['customer']} (${quote['value']:,.0f})", expanded=False):
        
        col_quote1, col_quote2, col_actions = st.columns([2, 2, 1])
        
        with col_quote1:
            st.markdown(f"**👤 Contact:** {quote['contact']}")
            st.markdown(f"**💰 Value:** ${quote['value']:,.0f}")
            st.markdown(f"**📊 Status:** <span style='color: {color}'>{quote['status']}</span>", unsafe_allow_html=True)
            st.markdown(f"**🎯 Probability:** {quote['probability']}%")
        
        with col_quote2:
            st.markdown(f"**📅 Created:** {quote['created_date']}")
            st.markdown(f"**⏰ Expires:** {quote['expiry_date']}")
            st.markdown(f"**📦 Products:** {', '.join(quote['products'])}")
            
            # Interactive probability slider
            new_probability = st.slider("Update Probability", 0, 100, quote['probability'], 
                                       key=f"prob_{quote['id']}")
            if new_probability != quote['probability']:
                create_sales_alert(f"Probability updated to {new_probability}%", "success")
        
        with col_actions:
            st.markdown("**Quick Actions:**")
            
            if st.button("👁️ View", key=f"view_{quote['id']}", use_container_width=True):
                st.session_state[f"view_quote_{quote['id']}"] = True
                st.rerun()
            
            if st.button("✏️ Edit", key=f"edit_{quote['id']}", use_container_width=True):
                st.session_state[f"edit_quote_{quote['id']}"] = True
                st.rerun()
            
            if quote['status'] == 'Approved':
                if st.button("📤 Send", key=f"send_{quote['id']}", use_container_width=True):
                    create_sales_alert(f"Quote {quote['id']} sent to {quote['customer']}", "success")
            
            if quote['status'] == 'Sent':
                if st.button("📞 Follow Up", key=f"follow_{quote['id']}", use_container_width=True):
                    create_sales_alert(f"Follow-up scheduled for {quote['customer']}", "info")
            
            # Status update dropdown
            statuses = ['Draft', 'Pending', 'Approved', 'Sent', 'Accepted', 'Rejected']
            current_status = quote['status']
            
            new_status = st.selectbox("Status", statuses,
                                    index=statuses.index(current_status) if current_status in statuses else 0,
                                    key=f"status_{quote['id']}")
            
            if new_status != current_status:
                create_sales_alert(f"Status updated to {new_status}", "success")
        
        # Show notes
        if quote.get('notes'):
            st.markdown("**📝 Notes:**")
            st.markdown(f"_{quote['notes']}_")
        
        # Show detailed view if requested
        if st.session_state.get(f"view_quote_{quote['id']}", False):
            create_quote_detail_view(quote)

def create_interactive_quote_builder():
    """Create interactive quote builder with live calculations."""
    
    st.markdown("---")
    st.markdown("#### 💰 Interactive Quote Builder")
    
    with st.form("interactive_quote_builder"):
        
        # Customer selection with search
        col_customer1, col_customer2 = st.columns(2)
        
        with col_customer1:
            st.markdown("**👤 Customer Information**")
            customer_type = st.radio("Customer Type", ["Existing Customer", "New Customer"])
            
            if customer_type == "Existing Customer":
                customer_name = st.selectbox("Select Customer", [
                    "Acme Corporation", "TechStart Inc.", "Global Industries", "Innovation Labs"
                ])
            else:
                customer_name = st.text_input("Company Name*")
                contact_name = st.text_input("Contact Name*")
                contact_email = st.text_input("Contact Email*")
        
        with col_customer2:
            quote_name = st.text_input("Quote Name*", placeholder="Q1 2025 Enterprise License")
            expiry_days = st.number_input("Valid for (days)", min_value=1, max_value=365, value=30)
            discount_percent = st.slider("Discount %", 0, 50, 0)
            
        # Product selection with live pricing
        st.markdown("**📦 Products & Services**")
        
        # Initialize session state for products
        if 'quote_products' not in st.session_state:
            st.session_state.quote_products = []
        
        # Product selection interface
        col_product1, col_product2, col_product3, col_product4 = st.columns(4)
        
        with col_product1:
            product_categories = ["Software Licenses", "Professional Services", "Support & Maintenance", "Hardware"]
            selected_category = st.selectbox("Category", product_categories)
        
        with col_product2:
            # Mock products based on category
            products = get_products_by_category(selected_category)
            selected_product = st.selectbox("Product", products)
        
        with col_product3:
            quantity = st.number_input("Quantity", min_value=1, value=1)
        
        with col_product4:
            if st.form_submit_button("➕ Add Product"):
                if selected_product:
                    product_price = get_product_price_by_name(selected_product)
                    st.session_state.quote_products.append({
                        'name': selected_product,
                        'category': selected_category,
                        'quantity': quantity,
                        'unit_price': product_price,
                        'total_price': quantity * product_price
                    })
                    st.rerun()
        
        # Display added products with live total calculation
        if st.session_state.quote_products:
            st.markdown("**📋 Quote Items**")
            
            total_amount = 0
            
            for i, product in enumerate(st.session_state.quote_products):
                col_item1, col_item2, col_item3, col_item4, col_item5 = st.columns([3, 1, 2, 2, 1])
                
                with col_item1:
                    st.markdown(f"**{product['name']}**")
                
                with col_item2:
                    st.markdown(f"Qty: {product['quantity']}")
                
                with col_item3:
                    st.markdown(f"${product['unit_price']:,.0f}")
                
                with col_item4:
                    st.markdown(f"**${product['total_price']:,.0f}**")
                
                with col_item5:
                    if st.button("🗑️", key=f"remove_product_{i}"):
                        st.session_state.quote_products.pop(i)
                        st.rerun()
                
                total_amount += product['total_price']
            
            # Live calculations
            st.markdown("---")
            col_calc1, col_calc2, col_calc3 = st.columns(3)
            
            with col_calc1:
                st.metric("Subtotal", f"${total_amount:,.0f}")
            
            with col_calc2:
                discount_amount = total_amount * (discount_percent / 100)
                st.metric("Discount", f"-${discount_amount:,.0f}", f"{discount_percent}%")
            
            with col_calc3:
                final_total = total_amount - discount_amount
                st.metric("**Total Amount**", f"**${final_total:,.0f}**")
        
        # Terms and notes
        st.markdown("**📝 Terms & Conditions**")
        
        col_terms1, col_terms2 = st.columns(2)
        
        with col_terms1:
            payment_terms = st.selectbox("Payment Terms", [
                "Net 30", "Net 15", "Due on Receipt", "50% Upfront + 50% on Delivery"
            ])
            
            delivery_terms = st.text_input("Delivery Timeline", placeholder="6-8 weeks from contract signing")
        
        with col_terms2:
            additional_notes = st.text_area("Additional Notes", 
                placeholder="Special terms, conditions, or client-specific information...")
        
        # Form submission
        col_submit1, col_submit2, col_submit3 = st.columns(3)
        
        with col_submit1:
            if st.form_submit_button("💾 Save as Draft", use_container_width=True):
                if customer_name and st.session_state.quote_products:
                    create_sales_alert("Quote saved as draft successfully!", "success")
                    st.session_state.show_interactive_quote_builder = False
                    st.session_state.quote_products = []
                    st.rerun()
        
        with col_submit2:
            if st.form_submit_button("✅ Submit for Approval", use_container_width=True):
                if customer_name and st.session_state.quote_products:
                    create_sales_alert("Quote submitted for approval!", "success")
                    st.session_state.show_interactive_quote_builder = False
                    st.session_state.quote_products = []
                    st.rerun()
        
        with col_submit3:
            if st.form_submit_button("❌ Cancel", use_container_width=True):
                st.session_state.show_interactive_quote_builder = False
                st.session_state.quote_products = []
                st.rerun()

def create_smart_templates_modal():
    """Create smart quote templates modal."""
    st.markdown("---")
    st.markdown("#### 🎨 Smart Quote Templates")
    
    # Template categories
    template_categories = {
        "Enterprise Solutions": [
            {"name": "Enterprise License Bundle", "description": "Complete enterprise software package", "value": 150000},
            {"name": "Custom Implementation", "description": "Tailored enterprise solution", "value": 250000}
        ],
        "Professional Services": [
            {"name": "Consulting Package", "description": "Strategy and implementation consulting", "value": 75000},
            {"name": "Training & Support", "description": "Comprehensive training program", "value": 35000}
        ],
        "SMB Solutions": [
            {"name": "Starter Package", "description": "Perfect for small businesses", "value": 25000},
            {"name": "Growth Package", "description": "Scaling solution for growing companies", "value": 45000}
        ]
    }
    
    col_template1, col_template2 = st.columns(2)
    
    with col_template1:
        selected_category = st.selectbox("Template Category", list(template_categories.keys()))
    
    with col_template2:
        if st.button("❌ Close Templates"):
            st.session_state.show_smart_templates = False
            st.rerun()
    
    # Display templates
    templates = template_categories[selected_category]
    
    for template in templates:
        col_temp1, col_temp2 = st.columns([3, 1])
        
        with col_temp1:
            st.markdown(f"**{template['name']}**")
            st.markdown(f"_{template['description']}_")
            st.markdown(f"Estimated Value: ${template['value']:,.0f}")
        
        with col_temp2:
            if st.button(f"📋 Use Template", key=f"template_{template['name']}"):
                create_sales_alert(f"Template '{template['name']}' loaded into quote builder!", "success")
                st.session_state.show_smart_templates = False
                st.session_state.show_interactive_quote_builder = True
                st.rerun()

def create_live_bulk_actions_modal():
    """Create live bulk actions modal."""
    st.markdown("---")
    st.markdown("#### 📤 Live Bulk Actions")
    
    col_bulk1, col_bulk2 = st.columns([3, 1])
    
    with col_bulk1:
        st.markdown("**Select Action:**")
        bulk_action = st.selectbox("Action Type", [
            "Send Selected Quotes", "Update Status", "Apply Discount", "Extend Expiry Date", "Generate Reports"
        ])
        
        if bulk_action == "Update Status":
            new_status = st.selectbox("New Status", ["Pending", "Approved", "Sent", "Rejected"])
        elif bulk_action == "Apply Discount":
            discount_percent = st.slider("Discount Percentage", 0, 50, 10)
        elif bulk_action == "Extend Expiry Date":
            extend_days = st.number_input("Extend by Days", min_value=1, max_value=365, value=30)
    
    with col_bulk2:
        if st.button("❌ Cancel"):
            st.session_state.show_live_bulk_actions = False
            st.rerun()
    
    # Mock selection of quotes
    st.markdown("**Select Quotes:**")
    selected_quotes = st.multiselect("Choose quotes to apply action", [
        "Q-2025-001 - Acme Corporation ($125K)",
        "Q-2025-002 - TechStart Inc. ($75K)", 
        "Q-2025-003 - Global Industries ($200K)"
    ])
    
    if selected_quotes and st.button("🚀 Execute Bulk Action"):
        create_sales_alert(f"Bulk action '{bulk_action}' applied to {len(selected_quotes)} quotes!", "success")
        st.session_state.show_live_bulk_actions = False
        st.rerun()

def create_realtime_quote_analytics():
    """Create real-time quote analytics modal."""
    st.markdown("---")
    st.markdown("#### 📊 Real-time Quote Analytics")
    
    # Mock analytics data
    col_analytics1, col_analytics2 = st.columns(2)
    
    with col_analytics1:
        st.markdown("**Quote Performance:**")
        st.metric("Conversion Rate", "68.5%", "↗️ +5.2%")
        st.metric("Avg. Quote Value", "$87K", "↗️ +12%")
        st.metric("Time to Close", "18 days", "↘️ -3 days")
    
    with col_analytics2:
        st.markdown("**Recent Trends:**")
        # Mock trend data
        trend_data = pd.DataFrame({
            'Date': pd.date_range('2025-10-01', periods=20, freq='D'),
            'Quotes': [5, 8, 12, 6, 9, 15, 7, 11, 13, 8, 16, 9, 12, 14, 10, 18, 11, 13, 15, 12]
        })
        st.line_chart(trend_data.set_index('Date'))
    
    if st.button("❌ Close Analytics"):
        st.session_state.show_realtime_analytics = False
        st.rerun()

def create_quote_detail_view(quote: Dict):
    """Create detailed quote view."""
    st.markdown("---")
    st.markdown(f"#### 📄 Quote Details: {quote['id']}")
    
    col_detail1, col_detail2 = st.columns(2)
    
    with col_detail1:
        st.markdown("**Customer Information:**")
        st.markdown(f"Company: {quote['customer']}")
        st.markdown(f"Contact: {quote['contact']}")
        st.markdown(f"Value: ${quote['value']:,.0f}")
    
    with col_detail2:
        st.markdown("**Quote Status:**")
        st.markdown(f"Status: {quote['status']}")
        st.markdown(f"Created: {quote['created_date']}")
        st.markdown(f"Expires: {quote['expiry_date']}")
    
    # Mock product details
    st.markdown("**Products:**")
    for product in quote['products']:
        st.markdown(f"• {product}")
    
    if st.button("❌ Close Details"):
        st.session_state[f"view_quote_{quote['id']}"] = False
        st.rerun()

# Helper functions for interactive features
def get_products_by_category(category: str) -> List[str]:
    """Get products by category."""
    products_map = {
        "Software Licenses": ["Enterprise License", "Professional License", "Starter License"],
        "Professional Services": ["Implementation Services", "Custom Development", "Consulting"],
        "Support & Maintenance": ["Premium Support", "Standard Support", "Maintenance Package"],
        "Hardware": ["Server Hardware", "Network Equipment", "Security Appliances"]
    }
    return products_map.get(category, [])

def get_product_price_by_name(product_name: str) -> int:
    """Get product price by name."""
    prices_map = {
        "Enterprise License": 50000,
        "Professional License": 25000,
        "Starter License": 10000,
        "Implementation Services": 75000,
        "Custom Development": 100000,
        "Consulting": 35000,
        "Premium Support": 15000,
        "Standard Support": 8000,
        "Maintenance Package": 5000,
        "Server Hardware": 25000,
        "Network Equipment": 15000,
        "Security Appliances": 20000
    }
    return prices_map.get(product_name, 10000)
def approve_request(request_id): pass
def reject_request(request_id): pass
def escalate_request(request_id): pass
def get_approval_workflows(): return []
def get_automation_statistics(): return {'active_rules': 12, 'total_rules': 15, 'executions_today': 45, 'time_saved_hours': 18}
def create_followup_automation(): st.info("Follow-up automation created!")
def create_scoring_automation(): st.info("Lead scoring automation created!")
def create_report_automation(): st.info("Report automation created!")
def get_automation_rules(): return []
def toggle_automation_rule(rule_id, is_active): pass
def delete_automation_rule(rule_id): pass

if __name__ == "__main__":
    create_sales_processing_interface()