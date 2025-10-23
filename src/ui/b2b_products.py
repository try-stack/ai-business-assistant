"""
Product Management System for B2B Sales Platform.
Comprehensive product catalog with pricing, inventory, categories, and lifecycle management.
"""

import streamlit as st
import sqlite3
import json
from datetime import datetime, date
from typing import Dict, List, Optional, Tuple
import pandas as pd
from b2b_styles import (
    load_b2b_sales_css, create_b2b_header, create_sales_metric_card,
    create_sales_alert
)

# Database setup
DB_PATH = "b2b_crm.db"

def init_product_database():
    """Initialize product management database tables."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Product categories table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS product_categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        description TEXT,
        parent_category_id INTEGER,
        is_active BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (parent_category_id) REFERENCES product_categories (id)
    )
    ''')
    
    # Products table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        sku TEXT UNIQUE,
        description TEXT,
        category_id INTEGER,
        base_price REAL DEFAULT 0,
        cost_price REAL DEFAULT 0,
        currency TEXT DEFAULT 'USD',
        unit_type TEXT DEFAULT 'each',
        stock_quantity INTEGER DEFAULT 0,
        min_stock_level INTEGER DEFAULT 0,
        max_stock_level INTEGER DEFAULT 1000,
        is_active BOOLEAN DEFAULT 1,
        is_service BOOLEAN DEFAULT 0,
        tags TEXT,
        specifications TEXT,
        images TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (category_id) REFERENCES product_categories (id)
    )
    ''')
    
    # Product pricing tiers table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS product_pricing (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER,
        tier_name TEXT,
        min_quantity INTEGER DEFAULT 1,
        max_quantity INTEGER,
        price REAL,
        discount_percentage REAL DEFAULT 0,
        valid_from DATE,
        valid_until DATE,
        is_active BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (product_id) REFERENCES products (id)
    )
    ''')
    
    # Product bundles table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS product_bundles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT,
        bundle_price REAL,
        discount_percentage REAL DEFAULT 0,
        is_active BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Bundle items table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS bundle_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        bundle_id INTEGER,
        product_id INTEGER,
        quantity INTEGER DEFAULT 1,
        FOREIGN KEY (bundle_id) REFERENCES product_bundles (id),
        FOREIGN KEY (product_id) REFERENCES products (id)
    )
    ''')
    
    # Product history/audit table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS product_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER,
        field_name TEXT,
        old_value TEXT,
        new_value TEXT,
        changed_by TEXT,
        changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (product_id) REFERENCES products (id)
    )
    ''')
    
    conn.commit()
    conn.close()
    
    # Insert default data
    insert_default_product_data()

def insert_default_product_data():
    """Insert default product categories and sample products."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Default categories
    default_categories = [
        ("Software Solutions", "Enterprise software products and services"),
        ("Hardware", "Physical hardware products and equipment"), 
        ("Consulting Services", "Professional consulting and implementation services"),
        ("Training & Support", "Training programs and ongoing support services"),
        ("Integration Services", "System integration and customization services")
    ]
    
    for name, description in default_categories:
        cursor.execute("""
            INSERT OR IGNORE INTO product_categories (name, description)
            VALUES (?, ?)
        """, (name, description))
    
    # Sample products
    sample_products = [
        {
            "name": "Enterprise CRM Platform",
            "sku": "CRM-ENT-001",
            "description": "Comprehensive customer relationship management platform for enterprise customers",
            "category": "Software Solutions",
            "base_price": 299.99,
            "cost_price": 150.00,
            "is_service": 0,
            "tags": "CRM,Enterprise,Cloud,SaaS",
            "specifications": '{"users": "unlimited", "storage": "1TB", "integrations": "200+", "support": "24/7"}'
        },
        {
            "name": "Implementation Consulting",
            "sku": "CONS-IMP-001", 
            "description": "Professional implementation and customization consulting services",
            "category": "Consulting Services",
            "base_price": 195.00,
            "cost_price": 120.00,
            "unit_type": "hour",
            "is_service": 1,
            "tags": "Consulting,Implementation,Professional Services",
            "specifications": '{"duration": "flexible", "expertise": "certified", "remote": "yes", "onsite": "available"}'
        },
        {
            "name": "API Integration Hub",
            "sku": "API-HUB-001",
            "description": "Centralized API management and integration platform",
            "category": "Software Solutions", 
            "base_price": 149.99,
            "cost_price": 75.00,
            "tags": "API,Integration,Middleware,Cloud",
            "specifications": '{"endpoints": "unlimited", "protocols": "REST,SOAP,GraphQL", "security": "OAuth2,JWT", "monitoring": "real-time"}'
        }
    ]
    
    for product in sample_products:
        # Get category ID
        cursor.execute("SELECT id FROM product_categories WHERE name = ?", (product["category"],))
        category_result = cursor.fetchone()
        category_id = category_result[0] if category_result else None
        
        cursor.execute("""
            INSERT OR IGNORE INTO products 
            (name, sku, description, category_id, base_price, cost_price, unit_type, is_service, tags, specifications)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            product["name"], product["sku"], product["description"], category_id,
            product["base_price"], product["cost_price"], product.get("unit_type", "each"),
            product["is_service"], product["tags"], product["specifications"]
        ))
    
    conn.commit()
    conn.close()

def create_product_management_interface():
    """Create the main product management interface."""
    
    load_b2b_sales_css()
    init_product_database()
    
    create_b2b_header("Product Management", "Comprehensive product catalog and inventory management system")
    
    # Main navigation tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📦 Product Catalog", "🏷️ Categories", "💰 Pricing & Bundles", "📊 Inventory", "📈 Analytics"
    ])
    
    with tab1:
        create_product_catalog_tab()
    
    with tab2:
        create_categories_tab()
    
    with tab3:
        create_pricing_bundles_tab()
    
    with tab4:
        create_inventory_tab()
    
    with tab5:
        create_product_analytics_tab()

def create_product_catalog_tab():
    """Create the product catalog management tab."""
    
    st.markdown("### 📦 Product Catalog")
    
    # Product overview metrics
    product_stats = get_product_statistics()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        create_sales_metric_card(
            "Total Products",
            str(product_stats['total_products']),
            f"{product_stats['active_products']} active",
            "positive"
        )
    
    with col2:
        create_sales_metric_card(
            "Categories",
            str(product_stats['categories']),
            "Organized catalog",
            "positive"
        )
    
    with col3:
        create_sales_metric_card(
            "Avg Price",
            f"${product_stats['avg_price']:.2f}",
            "Per product",
            "positive"
        )
    
    with col4:
        create_sales_metric_card(
            "Low Stock",
            str(product_stats['low_stock_items']),
            "Need attention",
            "warning"
        )
    
    # Action buttons
    st.markdown("---")
    col_action1, col_action2, col_action3, col_action4 = st.columns(4)
    
    with col_action1:
        if st.button("➕ Add New Product", use_container_width=True):
            st.session_state.show_add_product = True
    
    with col_action2:
        if st.button("📥 Import Products", use_container_width=True):
            st.session_state.show_import_products = True
    
    with col_action3:
        if st.button("📤 Export Catalog", use_container_width=True):
            export_product_catalog()
    
    with col_action4:
        if st.button("🔄 Bulk Update", use_container_width=True):
            st.session_state.show_bulk_update = True
    
    # Add/Edit product form
    if st.session_state.get("show_add_product", False):
        create_product_form()
    
    # Import products
    if st.session_state.get("show_import_products", False):
        create_import_products_form()
    
    # Product list with filters
    st.markdown("---")
    st.markdown("#### 🔍 Product Catalog")
    
    # Filters
    col_filter1, col_filter2, col_filter3, col_filter4 = st.columns(4)
    
    with col_filter1:
        category_filter = st.selectbox("Category", ["All Categories"] + get_category_names())
    
    with col_filter2:
        status_filter = st.selectbox("Status", ["All", "Active", "Inactive"])
    
    with col_filter3:
        type_filter = st.selectbox("Type", ["All Types", "Products", "Services"])
    
    with col_filter4:
        search_term = st.text_input("Search", placeholder="Product name or SKU...")
    
    # Get filtered products
    products = get_filtered_products(category_filter, status_filter, type_filter, search_term)
    
    if products:
        # Product cards
        for i in range(0, len(products), 2):
            cols = st.columns(2)
            
            for j, col in enumerate(cols):
                if i + j < len(products):
                    product = products[i + j]
                    
                    with col:
                        create_product_card(product)
    else:
        st.info("No products found matching the selected filters.")

def create_product_card(product: Dict):
    """Create a product display card."""
    
    status_color = "#10b981" if product['is_active'] else "#6b7280"
    status_text = "Active" if product['is_active'] else "Inactive"
    product_type = "Service" if product['is_service'] else "Product"
    
    with st.expander(f"📦 {product['name']} - {product['sku']}", expanded=False):
        
        col_prod1, col_prod2 = st.columns([2, 1])
        
        with col_prod1:
            st.markdown(f"**Description:** {product['description']}")
            st.markdown(f"**Category:** {product.get('category_name', 'Uncategorized')}")
            st.markdown(f"**Type:** {product_type}")
            
            if product['tags']:
                tags = product['tags'].split(',')
                tag_html = ' '.join([f"<span style='background: #e5e7eb; padding: 2px 6px; border-radius: 4px; font-size: 0.8rem; margin: 2px;'>{tag.strip()}</span>" for tag in tags])
                st.markdown(f"**Tags:** {tag_html}", unsafe_allow_html=True)
            
            # Specifications
            if product['specifications']:
                try:
                    specs = json.loads(product['specifications'])
                    st.markdown("**Specifications:**")
                    for key, value in specs.items():
                        st.markdown(f"• {key.replace('_', ' ').title()}: {value}")
                except json.JSONDecodeError:
                    st.markdown(f"**Specifications:** {product['specifications']}")
        
        with col_prod2:
            # Pricing info
            st.markdown(f"""
            <div style="text-align: center; padding: 1rem; background: linear-gradient(45deg, #667eea 0%, #764ba2 100%); 
                        border-radius: 10px; color: white; margin-bottom: 1rem;">
                <h3 style="margin: 0;">${product['base_price']:.2f}</h3>
                <p style="margin: 0; opacity: 0.9;">per {product['unit_type']}</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Status and stock
            st.markdown(f"**Status:** <span style='color: {status_color}'>●</span> {status_text}", unsafe_allow_html=True)
            
            if not product['is_service']:
                stock_color = "#ef4444" if product['stock_quantity'] <= product['min_stock_level'] else "#10b981"
                st.markdown(f"**Stock:** <span style='color: {stock_color}'>{product['stock_quantity']}</span> units", unsafe_allow_html=True)
            
            # Action buttons
            col_btn1, col_btn2 = st.columns(2)
            
            with col_btn1:
                if st.button("✏️ Edit", key=f"edit_product_{product['id']}"):
                    st.session_state.edit_product_id = product['id']
            
            with col_btn2:
                if st.button("📊 Details", key=f"details_product_{product['id']}"):
                    st.session_state.product_details_id = product['id']

def create_product_form(product_id: int = None):
    """Create product add/edit form."""
    
    st.markdown("---")
    title = "✏️ Edit Product" if product_id else "➕ Add New Product"
    st.markdown(f"#### {title}")
    
    # Get existing product data if editing
    existing_product = None
    if product_id:
        existing_product = get_product_by_id(product_id)
    
    with st.form("product_form"):
        
        col_form1, col_form2 = st.columns(2)
        
        with col_form1:
            name = st.text_input(
                "Product Name*",
                value=existing_product['name'] if existing_product else "",
                placeholder="Enter product name"
            )
            
            sku = st.text_input(
                "SKU (Stock Keeping Unit)*",
                value=existing_product['sku'] if existing_product else "",
                placeholder="PROD-001"
            )
            
            description = st.text_area(
                "Description",
                value=existing_product['description'] if existing_product else "",
                placeholder="Detailed product description",
                height=100
            )
            
            categories = get_category_options()
            category_id = st.selectbox(
                "Category",
                categories,
                index=0 if not existing_product else next((i for i, cat in enumerate(categories) if cat[0] == existing_product['category_id']), 0)
            )
        
        with col_form2:
            base_price = st.number_input(
                "Base Price ($)*",
                min_value=0.0,
                value=float(existing_product['base_price']) if existing_product else 0.0,
                step=0.01
            )
            
            cost_price = st.number_input(
                "Cost Price ($)",
                min_value=0.0,
                value=float(existing_product['cost_price']) if existing_product else 0.0,
                step=0.01
            )
            
            unit_type = st.selectbox(
                "Unit Type",
                ["each", "hour", "month", "year", "license", "user", "project"],
                index=0 if not existing_product else ["each", "hour", "month", "year", "license", "user", "project"].index(existing_product.get('unit_type', 'each'))
            )
            
            is_service = st.checkbox(
                "This is a service (not a physical product)",
                value=bool(existing_product['is_service']) if existing_product else False
            )
            
            is_active = st.checkbox(
                "Product is active",
                value=bool(existing_product['is_active']) if existing_product else True
            )
        
        # Inventory section (only for products, not services)
        if not (existing_product and existing_product['is_service']):
            st.markdown("**📦 Inventory Settings**")
            
            col_inv1, col_inv2, col_inv3 = st.columns(3)
            
            with col_inv1:
                stock_quantity = st.number_input(
                    "Current Stock",
                    min_value=0,
                    value=int(existing_product['stock_quantity']) if existing_product else 0
                )
            
            with col_inv2:
                min_stock_level = st.number_input(
                    "Min Stock Level",
                    min_value=0,
                    value=int(existing_product['min_stock_level']) if existing_product else 0
                )
            
            with col_inv3:
                max_stock_level = st.number_input(
                    "Max Stock Level",
                    min_value=1,
                    value=int(existing_product['max_stock_level']) if existing_product else 1000
                )
        else:
            stock_quantity = 0
            min_stock_level = 0
            max_stock_level = 0
        
        # Tags and specifications
        st.markdown("**🏷️ Additional Information**")
        
        tags = st.text_input(
            "Tags (comma-separated)",
            value=existing_product['tags'] if existing_product else "",
            placeholder="SaaS, Enterprise, Cloud"
        )
        
        # Dynamic specifications builder
        st.markdown("**Specifications:**")
        
        # Initialize specifications in session state
        if "product_specifications" not in st.session_state:
            if existing_product and existing_product['specifications']:
                try:
                    st.session_state.product_specifications = json.loads(existing_product['specifications'])
                except:
                    st.session_state.product_specifications = {}
            else:
                st.session_state.product_specifications = {}
        
        # Display current specifications
        specs_to_remove = []
        for i, (key, value) in enumerate(st.session_state.product_specifications.items()):
            col_spec1, col_spec2, col_spec3 = st.columns([2, 2, 1])
            
            with col_spec1:
                new_key = st.text_input(f"Spec Name", value=key, key=f"spec_key_{i}")
            
            with col_spec2:
                new_value = st.text_input(f"Spec Value", value=value, key=f"spec_value_{i}")
            
            with col_spec3:
                if st.button("🗑️", key=f"remove_spec_{i}", help="Remove specification"):
                    specs_to_remove.append(key)
            
            # Update specification if changed
            if new_key != key or new_value != value:
                if key in st.session_state.product_specifications:
                    del st.session_state.product_specifications[key]
                if new_key and new_value:
                    st.session_state.product_specifications[new_key] = new_value
        
        # Remove marked specifications
        for key in specs_to_remove:
            if key in st.session_state.product_specifications:
                del st.session_state.product_specifications[key]
        
        # Add new specification
        col_new_spec1, col_new_spec2, col_new_spec3 = st.columns([2, 2, 1])
        
        with col_new_spec1:
            new_spec_key = st.text_input("New Spec Name", key="new_spec_key")
        
        with col_new_spec2:
            new_spec_value = st.text_input("New Spec Value", key="new_spec_value")
        
        with col_new_spec3:
            if st.button("➕ Add"):
                if new_spec_key and new_spec_value:
                    st.session_state.product_specifications[new_spec_key] = new_spec_value
                    st.rerun()
        
        # Form submission
        col_submit1, col_submit2 = st.columns([1, 3])
        
        with col_submit1:
            submitted = st.form_submit_button("💾 Save Product", use_container_width=True)
        
        with col_submit2:
            if st.form_submit_button("❌ Cancel", use_container_width=True):
                st.session_state.show_add_product = False
                if "product_specifications" in st.session_state:
                    del st.session_state.product_specifications
                st.rerun()
        
        if submitted:
            if name and sku and base_price >= 0:
                # Prepare specifications JSON
                specifications_json = json.dumps(st.session_state.product_specifications) if st.session_state.product_specifications else ""
                
                success = save_product(
                    product_id, name, sku, description, category_id[0] if category_id else None,
                    base_price, cost_price, unit_type, is_service, is_active,
                    stock_quantity, min_stock_level, max_stock_level,
                    tags, specifications_json
                )
                
                if success:
                    action = "updated" if product_id else "created"
                    create_sales_alert(f"Product '{name}' {action} successfully!", "success")
                    st.session_state.show_add_product = False
                    if "product_specifications" in st.session_state:
                        del st.session_state.product_specifications
                    st.rerun()
                else:
                    create_sales_alert("Error saving product. Please check all fields and try again.", "error")
            else:
                create_sales_alert("Please fill in all required fields (Name, SKU, Price).", "warning")

def create_categories_tab():
    """Create the categories management tab."""
    
    st.markdown("### 🏷️ Product Categories")
    
    # Category statistics
    category_stats = get_category_statistics()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        create_sales_metric_card(
            "Total Categories",
            str(category_stats['total_categories']),
            f"{category_stats['active_categories']} active",
            "positive"
        )
    
    with col2:
        create_sales_metric_card(
            "Avg Products/Category",
            f"{category_stats['avg_products_per_category']:.1f}",
            "Distribution",
            "positive"
        )
    
    with col3:
        create_sales_metric_card(
            "Uncategorized Products",
            str(category_stats['uncategorized_products']),
            "Need assignment",
            "warning"
        )
    
    # Add category button
    if st.button("➕ Add New Category"):
        st.session_state.show_add_category = True
    
    # Add category form
    if st.session_state.get("show_add_category", False):
        create_category_form()
    
    # Categories list
    st.markdown("---")
    st.markdown("#### 📁 Categories")
    
    categories = get_all_categories()
    
    if categories:
        for category in categories:
            with st.expander(f"📁 {category['name']} ({category['product_count']} products)", expanded=False):
                
                col_cat1, col_cat2 = st.columns([3, 1])
                
                with col_cat1:
                    st.markdown(f"**Description:** {category['description'] or 'No description provided'}")
                    st.markdown(f"**Products:** {category['product_count']}")
                    st.markdown(f"**Status:** {'Active' if category['is_active'] else 'Inactive'}")
                    st.markdown(f"**Created:** {category['created_at']}")
                
                with col_cat2:
                    if st.button("✏️ Edit Category", key=f"edit_cat_{category['id']}"):
                        st.session_state.edit_category_id = category['id']
                    
                    if st.button("🗑️ Delete Category", key=f"delete_cat_{category['id']}"):
                        if delete_category(category['id']):
                            create_sales_alert(f"Category '{category['name']}' deleted successfully!", "success")
                            st.rerun()
    else:
        st.info("No categories found. Create your first category to organize your products.")

def create_pricing_bundles_tab():
    """Create the pricing and bundles management tab."""
    
    st.markdown("### 💰 Pricing & Product Bundles")
    
    # Sub-tabs for pricing features
    subtab1, subtab2, subtab3 = st.tabs([
        "💵 Pricing Tiers", "📦 Product Bundles", "🏷️ Discount Management"
    ])
    
    with subtab1:
        create_pricing_tiers_section()
    
    with subtab2:
        create_bundles_section()
    
    with subtab3:
        create_discounts_section()

def create_inventory_tab():
    """Create the inventory management tab."""
    
    st.markdown("### 📊 Inventory Management")
    
    # Inventory overview
    inventory_stats = get_inventory_statistics()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        create_sales_metric_card(
            "Total Items",
            str(inventory_stats['total_items']),
            "In inventory",
            "positive"
        )
    
    with col2:
        create_sales_metric_card(
            "Low Stock",
            str(inventory_stats['low_stock']),
            "Need reorder",
            "warning"
        )
    
    with col3:
        create_sales_metric_card(
            "Out of Stock",
            str(inventory_stats['out_of_stock']),
            "Urgent attention",
            "error"
        )
    
    with col4:
        create_sales_metric_card(
            "Total Value",
            f"${inventory_stats['total_value']:,.2f}",
            "Inventory worth",
            "positive"
        )
    
    # Inventory alerts
    st.markdown("---")
    st.markdown("#### ⚠️ Inventory Alerts")
    
    low_stock_products = get_low_stock_products()
    
    if low_stock_products:
        for product in low_stock_products:
            alert_type = "error" if product['stock_quantity'] == 0 else "warning"
            status_text = "Out of Stock" if product['stock_quantity'] == 0 else "Low Stock"
            
            create_sales_alert(
                f"{status_text}: {product['name']} (SKU: {product['sku']}) - {product['stock_quantity']} units remaining",
                alert_type
            )
    else:
        st.success("✅ All products are adequately stocked!")
    
    # Stock management tools
    st.markdown("---")
    st.markdown("#### 🔧 Stock Management Tools")
    
    col_tool1, col_tool2, col_tool3 = st.columns(3)
    
    with col_tool1:
        if st.button("📥 Stock Adjustment", use_container_width=True):
            st.session_state.show_stock_adjustment = True
    
    with col_tool2:
        if st.button("📊 Inventory Report", use_container_width=True):
            generate_inventory_report()
    
    with col_tool3:
        if st.button("🔄 Reorder Suggestions", use_container_width=True):
            show_reorder_suggestions()

def create_product_analytics_tab():
    """Create the product analytics tab."""
    
    st.markdown("### 📈 Product Analytics")
    
    # Analytics overview
    analytics_data = get_product_analytics_data()
    
    # Top performing products
    st.markdown("#### 🏆 Top Performing Products")
    
    if analytics_data['top_products']:
        for i, product in enumerate(analytics_data['top_products'], 1):
            col_rank, col_details = st.columns([1, 4])
            
            with col_rank:
                st.markdown(f"**#{i}**")
            
            with col_details:
                st.markdown(f"**{product['name']}** - ${product['revenue']:,.2f} revenue, {product['units_sold']} units sold")
    
    # Category performance
    st.markdown("---")
    st.markdown("#### 📊 Category Performance")
    
    if analytics_data['category_performance']:
        df_categories = pd.DataFrame(analytics_data['category_performance'])
        st.bar_chart(df_categories.set_index('category')['revenue'])
    
    # Trends and insights
    st.markdown("---")
    st.markdown("#### 📈 Trends & Insights")
    
    col_insight1, col_insight2 = st.columns(2)
    
    with col_insight1:
        st.markdown("**📈 Growth Insights:**")
        for insight in analytics_data['growth_insights']:
            st.markdown(f"• {insight}")
    
    with col_insight2:
        st.markdown("**🎯 Recommendations:**")
        for recommendation in analytics_data['recommendations']:
            st.markdown(f"• {recommendation}")

# Database helper functions

def get_product_statistics() -> Dict:
    """Get product statistics."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Get basic product stats
    cursor.execute("SELECT COUNT(*) FROM products")
    total_products = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM products WHERE is_active = 1")
    active_products = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(DISTINCT category_id) FROM products WHERE category_id IS NOT NULL")
    categories = cursor.fetchone()[0]
    
    cursor.execute("SELECT AVG(base_price) FROM products WHERE is_active = 1")
    avg_price_result = cursor.fetchone()[0]
    avg_price = avg_price_result if avg_price_result else 0
    
    cursor.execute("SELECT COUNT(*) FROM products WHERE stock_quantity <= min_stock_level AND is_service = 0")
    low_stock_items = cursor.fetchone()[0]
    
    conn.close()
    
    return {
        'total_products': total_products,
        'active_products': active_products,
        'categories': categories,
        'avg_price': avg_price,
        'low_stock_items': low_stock_items
    }

def get_category_names() -> List[str]:
    """Get list of category names."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT name FROM product_categories WHERE is_active = 1 ORDER BY name")
    categories = [row[0] for row in cursor.fetchall()]
    
    conn.close()
    return categories

def get_filtered_products(category_filter: str, status_filter: str, type_filter: str, search_term: str) -> List[Dict]:
    """Get filtered product list."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    query = """
    SELECT p.*, pc.name as category_name 
    FROM products p
    LEFT JOIN product_categories pc ON p.category_id = pc.id
    WHERE 1=1
    """
    params = []
    
    if category_filter and category_filter != "All Categories":
        query += " AND pc.name = ?"
        params.append(category_filter)
    
    if status_filter == "Active":
        query += " AND p.is_active = 1"
    elif status_filter == "Inactive":
        query += " AND p.is_active = 0"
    
    if type_filter == "Products":
        query += " AND p.is_service = 0"
    elif type_filter == "Services":
        query += " AND p.is_service = 1"
    
    if search_term:
        query += " AND (p.name LIKE ? OR p.sku LIKE ?)"
        params.extend([f"%{search_term}%", f"%{search_term}%"])
    
    query += " ORDER BY p.name"
    
    cursor.execute(query, params)
    columns = [description[0] for description in cursor.description]
    products = [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    conn.close()
    return products

def get_category_options() -> List[Tuple]:
    """Get category options for selectbox."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, name FROM product_categories WHERE is_active = 1 ORDER BY name")
    categories = cursor.fetchall()
    
    conn.close()
    return categories

def save_product(product_id: int, name: str, sku: str, description: str, category_id: int,
                base_price: float, cost_price: float, unit_type: str, is_service: bool,
                is_active: bool, stock_quantity: int, min_stock_level: int, max_stock_level: int,
                tags: str, specifications: str) -> bool:
    """Save product to database."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        if product_id:
            # Update existing product
            cursor.execute("""
                UPDATE products SET
                name = ?, sku = ?, description = ?, category_id = ?, base_price = ?,
                cost_price = ?, unit_type = ?, is_service = ?, is_active = ?,
                stock_quantity = ?, min_stock_level = ?, max_stock_level = ?,
                tags = ?, specifications = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (name, sku, description, category_id, base_price, cost_price,
                  unit_type, is_service, is_active, stock_quantity, min_stock_level,
                  max_stock_level, tags, specifications, product_id))
        else:
            # Insert new product
            cursor.execute("""
                INSERT INTO products 
                (name, sku, description, category_id, base_price, cost_price, unit_type,
                 is_service, is_active, stock_quantity, min_stock_level, max_stock_level,
                 tags, specifications)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (name, sku, description, category_id, base_price, cost_price,
                  unit_type, is_service, is_active, stock_quantity, min_stock_level,
                  max_stock_level, tags, specifications))
        
        conn.commit()
        conn.close()
        return True
        
    except Exception as e:
        print(f"Error saving product: {e}")
        return False

# Placeholder functions for remaining features

def create_category_form(): pass
def get_category_statistics(): return {'total_categories': 5, 'active_categories': 5, 'avg_products_per_category': 2.4, 'uncategorized_products': 0}
def get_all_categories(): return []
def delete_category(category_id): return True
def create_pricing_tiers_section(): st.info("Pricing tiers management coming soon!")
def create_bundles_section(): st.info("Product bundles management coming soon!")
def create_discounts_section(): st.info("Discount management coming soon!")
def get_inventory_statistics(): return {'total_items': 150, 'low_stock': 5, 'out_of_stock': 2, 'total_value': 125000}
def get_low_stock_products(): return []
def generate_inventory_report(): st.info("Generating inventory report...")
def show_reorder_suggestions(): st.info("Showing reorder suggestions...")
def get_product_analytics_data(): return {'top_products': [], 'category_performance': [], 'growth_insights': [], 'recommendations': []}
def export_product_catalog(): st.info("Exporting product catalog...")
def create_import_products_form(): st.info("Product import feature coming soon!")
def get_product_by_id(product_id): return None

if __name__ == "__main__":
    create_product_management_interface()