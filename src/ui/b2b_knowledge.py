"""
Sales Knowledge Base module for B2B sales support.
Provides product information, sales scripts, objection handling, and competitive analysis.
"""

import streamlit as st
import json
from datetime import datetime
from typing import Dict, List, Optional
from b2b_styles import (
    load_b2b_sales_css, create_b2b_header, create_sales_alert,
    create_sales_metric_card
)

# Sample sales knowledge base data
SALES_KNOWLEDGE_BASE = {
    "products": {
        "enterprise_ai": {
            "name": "Enterprise AI Platform",
            "description": "Complete AI-powered business automation solution",
            "price_range": "$50K - $250K annually",
            "key_features": [
                "Advanced machine learning algorithms",
                "Real-time data processing",
                "Custom AI model training", 
                "Enterprise-grade security",
                "24/7 support and monitoring"
            ],
            "use_cases": [
                "Customer service automation",
                "Predictive analytics",
                "Process optimization",
                "Risk management"
            ],
            "roi_metrics": {
                "avg_roi": "320%",
                "payback_period": "8-12 months",
                "efficiency_gain": "65%"
            }
        },
        "sales_ai": {
            "name": "Sales AI Assistant", 
            "description": "AI-powered sales acceleration and lead management",
            "price_range": "$15K - $75K annually",
            "key_features": [
                "Lead scoring and qualification",
                "Automated follow-up sequences",
                "Sales conversation intelligence",
                "Pipeline forecasting",
                "CRM integration"
            ],
            "use_cases": [
                "Lead qualification",
                "Sales coaching",
                "Revenue forecasting",
                "Customer segmentation"
            ],
            "roi_metrics": {
                "avg_roi": "450%",
                "payback_period": "4-6 months", 
                "efficiency_gain": "85%"
            }
        }
    },
    
    "objection_handling": {
        "price_too_high": {
            "objection": "Your solution is too expensive",
            "responses": [
                "I understand cost is a concern. Let me show you the ROI calculations based on your current processes.",
                "What specific budget range were you considering? I might be able to customize a solution that fits.",
                "Many of our clients initially had the same concern, but found the efficiency gains paid for the investment within 6 months.",
                "Let's break down the total cost of ownership versus your current solution. Often the hidden costs make our solution more economical."
            ],
            "follow_up_questions": [
                "What budget range were you planning for this initiative?",
                "How are you currently handling these processes and what does that cost you?",
                "What would need to happen for the ROI to make sense for your organization?"
            ]
        },
        "not_ready": {
            "objection": "We're not ready to make a decision yet",
            "responses": [
                "I completely understand. What information would help you feel more confident about moving forward?",
                "That's fine. What timeline are you working with for implementing a solution?",
                "What factors need to be in place before you'd be ready to proceed?",
                "Would it be helpful if I prepared a detailed implementation timeline for when you are ready?"
            ],
            "follow_up_questions": [
                "What's your ideal timeline for implementing a solution like this?",
                "What other stakeholders need to be involved in this decision?",
                "Are there any upcoming events or deadlines that might affect your timing?"
            ]
        },
        "need_to_think": {
            "objection": "I need to think about it",
            "responses": [
                "Of course, this is an important decision. What specific aspects would you like to think through?",
                "I understand. What questions can I answer to help with your evaluation?",
                "That's perfectly reasonable. What would be most helpful - more information, a trial period, or speaking with current clients?",
                "What concerns or questions are weighing on your mind? I'd be happy to address them."
            ],
            "follow_up_questions": [
                "What are the main factors you'll be considering?",
                "When would be a good time to follow up with you?",
                "Who else will be involved in your evaluation process?"
            ]
        }
    },
    
    "sales_scripts": {
        "discovery_questions": [
            "Tell me about your current process for [specific area]",
            "What challenges are you facing with your existing solution?",
            "How is this impacting your team's productivity?",
            "What would an ideal solution look like for your organization?",
            "Who else is involved in evaluating solutions like this?",
            "What's driving the need to address this now?",
            "How do you currently measure success in this area?",
            "What's your timeline for implementing a new solution?"
        ],
        "qualification_questions": [
            "What's your budget range for this type of solution?",
            "Who would be the primary users of this system?",
            "What approval process is required for purchasing decisions?",
            "Have you evaluated other solutions? What did you like/dislike?",
            "What integration requirements do you have?",
            "What are your must-have features versus nice-to-haves?",
            "How do you prefer to implement new technology solutions?",
            "What support and training requirements do you anticipate?"
        ],
        "closing_questions": [
            "Based on what we've discussed, does this solution address your key needs?",
            "What would need to happen for us to move forward with this?",
            "Are there any remaining concerns I can address?",
            "What's the best next step from your perspective?",
            "When would you like to get started with implementation?",
            "Should we prepare a formal proposal for your review?",
            "Who else needs to be involved in finalizing this decision?",
            "What questions do you have about our implementation process?"
        ]
    },
    
    "competitive_analysis": {
        "competitor_a": {
            "name": "TechCorp Solutions",
            "strengths": ["Market leader", "Established brand", "Wide feature set"],
            "weaknesses": ["High cost", "Complex implementation", "Poor customer service"],
            "differentiators": [
                "Our solution is 40% more cost-effective",
                "Implementation time is 50% faster",
                "Dedicated customer success manager included",
                "Better ROI with faster time to value"
            ]
        },
        "competitor_b": {
            "name": "CloudTech Systems", 
            "strengths": ["Cloud-native", "Modern UI", "Good marketing"],
            "weaknesses": ["Limited customization", "Scaling issues", "New to market"],
            "differentiators": [
                "More mature and proven solution",
                "Better enterprise security and compliance",
                "More flexible customization options",
                "Stronger integration capabilities"
            ]
        }
    },
    
    "case_studies": {
        "manufacturing_client": {
            "industry": "Manufacturing",
            "company_size": "500-1000 employees", 
            "challenge": "Manual quality control processes causing delays and errors",
            "solution": "AI-powered quality inspection system",
            "results": {
                "efficiency_gain": "75% faster inspection process",
                "error_reduction": "90% fewer quality issues",
                "cost_savings": "$2M annually in rework costs",
                "roi": "380% ROI in first year"
            }
        },
        "financial_client": {
            "industry": "Financial Services",
            "company_size": "1000+ employees",
            "challenge": "Fraud detection taking too long, missing threats",
            "solution": "Real-time AI fraud detection system", 
            "results": {
                "detection_speed": "99% faster fraud detection",
                "accuracy": "95% reduction in false positives",
                "savings": "$15M prevented fraud annually",
                "roi": "520% ROI in 8 months"
            }
        }
    }
}

def create_sales_knowledge_interface():
    """Create the sales knowledge base interface."""
    
    load_b2b_sales_css()
    
    create_b2b_header("Sales Knowledge Base", "Product info, objection handling, competitive analysis, and sales resources")
    
    # Main navigation tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🏢 Products", "⚠️ Objections", "📝 Scripts", "⚔️ Competition", "📊 Case Studies"
    ])
    
    with tab1:
        create_product_info()
    
    with tab2:
        create_objection_handling()
    
    with tab3:
        create_sales_scripts()
    
    with tab4:
        create_competitive_analysis()
    
    with tab5:
        create_case_studies()

def create_product_info():
    """Create the product information section."""
    
    st.markdown("### 🏢 Product Portfolio")
    
    for product_id, product in SALES_KNOWLEDGE_BASE["products"].items():
        with st.expander(f"📦 {product['name']}", expanded=False):
            
            # Product overview
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"**Description:** {product['description']}")
                st.markdown(f"**Price Range:** {product['price_range']}")
                
                st.markdown("**Key Features:**")
                for feature in product['key_features']:
                    st.markdown(f"• {feature}")
                
                st.markdown("**Use Cases:**")
                for use_case in product['use_cases']:
                    st.markdown(f"• {use_case}")
            
            with col2:
                st.markdown("**ROI Metrics:**")
                metrics = product['roi_metrics']
                
                create_sales_metric_card(
                    "Average ROI", 
                    metrics['avg_roi'],
                    "Based on customer data",
                    "positive"
                )
                
                st.markdown(f"**Payback Period:** {metrics['payback_period']}")
                st.markdown(f"**Efficiency Gain:** {metrics['efficiency_gain']}")
            
            # Action buttons
            col_btn1, col_btn2, col_btn3 = st.columns(3)
            
            with col_btn1:
                if st.button(f"📋 Generate Pitch", key=f"pitch_{product_id}"):
                    generate_product_pitch(product)
            
            with col_btn2:
                if st.button(f"💰 ROI Calculator", key=f"roi_{product_id}"):
                    st.session_state.show_roi_calculator = product_id
            
            with col_btn3:
                if st.button(f"📧 Email Template", key=f"email_{product_id}"):
                    generate_email_template(product)
    
    # ROI Calculator
    if st.session_state.get("show_roi_calculator"):
        show_roi_calculator(st.session_state.show_roi_calculator)

def create_objection_handling():
    """Create the objection handling section."""
    
    st.markdown("### ⚠️ Common Objections & Responses")
    
    # Search and filter
    search_term = st.text_input("🔍 Search objections:", placeholder="e.g., price, timeline, features...")
    
    objections = SALES_KNOWLEDGE_BASE["objection_handling"]
    
    for obj_id, objection_data in objections.items():
        if not search_term or search_term.lower() in objection_data['objection'].lower():
            
            st.markdown("---")
            st.markdown(f"#### ❗ {objection_data['objection']}")
            
            # Response options
            st.markdown("**💬 Suggested Responses:**")
            
            for i, response in enumerate(objection_data['responses'], 1):
                with st.expander(f"Response Option {i}", expanded=False):
                    st.markdown(response)
                    
                    col_copy1, col_copy2 = st.columns([1, 3])
                    
                    with col_copy1:
                        if st.button(f"📋 Copy", key=f"copy_response_{obj_id}_{i}"):
                            st.code(response, language="text")
                            create_sales_alert("Response copied to clipboard area above!", "success")
            
            # Follow-up questions
            if objection_data.get('follow_up_questions'):
                st.markdown("**❓ Follow-up Questions:**")
                
                for question in objection_data['follow_up_questions']:
                    st.markdown(f"• {question}")
            
            # Practice area
            with st.expander("🎭 Practice Response", expanded=False):
                practice_response = st.text_area(
                    "Write your own response to this objection:",
                    key=f"practice_{obj_id}",
                    height=100
                )
                
                if st.button(f"💡 Get Feedback", key=f"feedback_{obj_id}"):
                    if practice_response:
                        provide_response_feedback(practice_response, objection_data['objection'])
                    else:
                        st.warning("Please write a response first!")

def create_sales_scripts():
    """Create the sales scripts section."""
    
    st.markdown("### 📝 Sales Scripts & Question Banks")
    
    scripts = SALES_KNOWLEDGE_BASE["sales_scripts"]
    
    # Discovery Questions
    st.markdown("#### 🔍 Discovery Questions")
    st.markdown("Use these questions to understand prospect needs and pain points:")
    
    for i, question in enumerate(scripts["discovery_questions"], 1):
        col1, col2 = st.columns([4, 1])
        
        with col1:
            st.markdown(f"**{i}.** {question}")
        
        with col2:
            if st.button("📋", key=f"copy_discovery_{i}", help="Copy question"):
                st.code(question, language="text")
    
    st.markdown("---")
    
    # Qualification Questions
    st.markdown("#### 🎯 Qualification Questions")
    st.markdown("Use these to qualify prospects and understand their requirements:")
    
    for i, question in enumerate(scripts["qualification_questions"], 1):
        col1, col2 = st.columns([4, 1])
        
        with col1:
            st.markdown(f"**{i}.** {question}")
        
        with col2:
            if st.button("📋", key=f"copy_qual_{i}", help="Copy question"):
                st.code(question, language="text")
    
    st.markdown("---")
    
    # Closing Questions
    st.markdown("#### 🎯 Closing Questions")
    st.markdown("Use these to move prospects toward a decision:")
    
    for i, question in enumerate(scripts["closing_questions"], 1):
        col1, col2 = st.columns([4, 1])
        
        with col1:
            st.markdown(f"**{i}.** {question}")
        
        with col2:
            if st.button("📋", key=f"copy_close_{i}", help="Copy question"):
                st.code(question, language="text")
    
    # Custom script builder
    st.markdown("---")
    st.markdown("#### 🛠️ Custom Script Builder")
    
    with st.expander("Build Custom Call Script", expanded=False):
        script_type = st.selectbox(
            "Script Type:",
            ["Discovery Call", "Demo Call", "Follow-up Call", "Closing Call"]
        )
        
        prospect_info = st.text_input("Prospect Company/Industry:")
        key_objectives = st.multiselect(
            "Key Call Objectives:",
            ["Understand needs", "Qualify budget", "Identify decision makers", 
             "Present solution", "Address concerns", "Schedule next step"]
        )
        
        if st.button("🚀 Generate Script"):
            generate_custom_script(script_type, prospect_info, key_objectives)

def create_competitive_analysis():
    """Create the competitive analysis section."""
    
    st.markdown("### ⚔️ Competitive Analysis")
    
    competitors = SALES_KNOWLEDGE_BASE["competitive_analysis"]
    
    for comp_id, competitor in competitors.items():
        with st.expander(f"🏢 {competitor['name']}", expanded=False):
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### ✅ Strengths")
                for strength in competitor['strengths']:
                    st.markdown(f"• {strength}")
                
                st.markdown("#### ❌ Weaknesses")
                for weakness in competitor['weaknesses']:
                    st.markdown(f"• {weakness}")
            
            with col2:
                st.markdown("#### 🎯 Our Differentiators")
                for diff in competitor['differentiators']:
                    st.markdown(f"• {diff}")
            
            # Battle card generator
            if st.button(f"📋 Generate Battle Card", key=f"battle_{comp_id}"):
                generate_battle_card(competitor)

def create_case_studies():
    """Create the case studies section."""
    
    st.markdown("### 📊 Customer Case Studies")
    
    case_studies = SALES_KNOWLEDGE_BASE["case_studies"]
    
    for case_id, case_study in case_studies.items():
        with st.expander(f"🏢 {case_study['industry']} Success Story", expanded=False):
            
            # Case overview
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"**Industry:** {case_study['industry']}")
                st.markdown(f"**Company Size:** {case_study['company_size']}")
                st.markdown(f"**Challenge:** {case_study['challenge']}")
                st.markdown(f"**Solution:** {case_study['solution']}")
            
            with col2:
                st.markdown("**📈 Results:**")
                results = case_study['results']
                
                for metric, value in results.items():
                    metric_formatted = metric.replace('_', ' ').title()
                    st.markdown(f"**{metric_formatted}:** {value}")
            
            # Action buttons
            col_btn1, col_btn2, col_btn3 = st.columns(3)
            
            with col_btn1:
                if st.button(f"📧 Email Case Study", key=f"email_case_{case_id}"):
                    generate_case_study_email(case_study)
            
            with col_btn2:
                if st.button(f"📊 Create Slides", key=f"slides_case_{case_id}"):
                    st.info("Slide generation coming soon!")
            
            with col_btn3:
                if st.button(f"💬 Use in Pitch", key=f"pitch_case_{case_id}"):
                    generate_case_study_pitch(case_study)

def generate_product_pitch(product: Dict):
    """Generate a product pitch."""
    pitch = f"""
    ## 🎯 {product['name']} Sales Pitch

    ### Opening Hook
    "Many companies in your industry are struggling with [relevant challenge]. Our {product['name']} has helped similar organizations achieve {product['roi_metrics']['avg_roi']} ROI in just {product['roi_metrics']['payback_period']}."

    ### Problem Statement
    "{product['description']} addresses the key challenges of [insert prospect's specific pain points]."

    ### Solution Overview
    **Key Benefits:**
    """
    
    for feature in product['key_features']:
        pitch += f"- {feature}\n"
    
    pitch += f"""
    ### Value Proposition
    - **ROI:** {product['roi_metrics']['avg_roi']} average return
    - **Efficiency:** {product['roi_metrics']['efficiency_gain']} improvement
    - **Payback:** {product['roi_metrics']['payback_period']}

    ### Call to Action
    "Would you like to see how this could work specifically for your organization? I can show you a demo tailored to your use case."
    """
    
    st.markdown(pitch)
    
    if st.button("📋 Copy Pitch"):
        create_sales_alert("Pitch copied to clipboard!", "success")

def show_roi_calculator(product_id: str):
    """Show ROI calculator for a product."""
    st.markdown("---")
    st.markdown("### 💰 ROI Calculator")
    
    with st.form("roi_calculator"):
        st.markdown("**Enter Customer Information:**")
        
        col1, col2 = st.columns(2)
        
        with col1:
            current_cost = st.number_input("Current Annual Cost ($)", min_value=0.0, value=100000.0)
            employees_affected = st.number_input("Employees Affected", min_value=1, value=50)
            avg_hourly_rate = st.number_input("Average Hourly Rate ($)", min_value=0.0, value=75.0)
        
        with col2:
            time_saved_per_day = st.number_input("Time Saved Per Employee (hours/day)", min_value=0.0, value=2.0)
            working_days_per_year = st.number_input("Working Days Per Year", min_value=1, value=250)
            our_solution_cost = st.number_input("Our Solution Annual Cost ($)", min_value=0.0, value=75000.0)
        
        if st.form_submit_button("📊 Calculate ROI"):
            # Calculate savings
            annual_time_saved = employees_affected * time_saved_per_day * working_days_per_year
            annual_cost_savings = annual_time_saved * avg_hourly_rate
            net_savings = annual_cost_savings - our_solution_cost
            roi_percentage = (net_savings / our_solution_cost) * 100
            payback_months = (our_solution_cost / (annual_cost_savings / 12))
            
            # Display results
            st.markdown("### 📈 ROI Results")
            
            col_result1, col_result2, col_result3, col_result4 = st.columns(4)
            
            with col_result1:
                create_sales_metric_card(
                    "Annual Savings",
                    f"${annual_cost_savings:,.0f}",
                    f"{annual_time_saved:,.0f} hours saved",
                    "positive"
                )
            
            with col_result2:
                create_sales_metric_card(
                    "Net Benefit",
                    f"${net_savings:,.0f}",
                    "After solution cost",
                    "positive" if net_savings > 0 else "warning"
                )
            
            with col_result3:
                create_sales_metric_card(
                    "ROI",
                    f"{roi_percentage:.0f}%",
                    "Return on investment",
                    "positive" if roi_percentage > 0 else "warning"
                )
            
            with col_result4:
                create_sales_metric_card(
                    "Payback Period",
                    f"{payback_months:.1f} months",
                    "Time to break even",
                    "positive"
                )
    
    if st.button("❌ Close Calculator"):
        if "show_roi_calculator" in st.session_state:
            del st.session_state.show_roi_calculator
        st.rerun()

def generate_email_template(product: Dict):
    """Generate an email template for a product."""
    email_template = f"""
    **Subject:** Transform Your Operations with {product['name']} - {product['roi_metrics']['avg_roi']} ROI

    Hi [Prospect Name],

    I hope this email finds you well. I wanted to reach out because I believe {product['name']} could significantly benefit your organization.

    **The Challenge:**
    Many companies like yours struggle with [insert specific pain point based on discovery].

    **The Solution:**
    {product['description']} - specifically designed to address these exact challenges.

    **Key Benefits for Your Organization:**
    """
    
    for feature in product['key_features'][:3]:  # Show top 3 features
        email_template += f"• {feature}\n"
    
    email_template += f"""
    **Proven Results:**
    Our clients typically see:
    - {product['roi_metrics']['avg_roi']} ROI
    - {product['roi_metrics']['efficiency_gain']} efficiency improvement
    - Payback in just {product['roi_metrics']['payback_period']}

    **Next Steps:**
    I'd love to show you how this could work specifically for [Company Name]. Are you available for a brief 15-minute demo this week?

    Best regards,
    [Your Name]
    """
    
    st.markdown("### 📧 Email Template")
    st.code(email_template, language="text")
    
    if st.button("📋 Copy Email"):
        create_sales_alert("Email template copied!", "success")

def provide_response_feedback(response: str, objection: str):
    """Provide feedback on objection handling response."""
    # Simple feedback based on response characteristics
    feedback = []
    
    if len(response) < 50:
        feedback.append("❌ Response might be too brief. Consider adding more detail.")
    
    if "I understand" in response or "I see" in response:
        feedback.append("✅ Good - Shows empathy and understanding")
    
    if "?" in response:
        feedback.append("✅ Good - Includes a question to engage the prospect")
    
    if response.isupper():
        feedback.append("❌ Avoid using all caps - it seems aggressive")
    
    if not feedback:
        feedback.append("✅ This looks like a solid response!")
    
    st.markdown("### 💡 Feedback on Your Response:")
    
    for item in feedback:
        st.markdown(item)

def generate_battle_card(competitor: Dict):
    """Generate a competitive battle card."""
    battle_card = f"""
    ## ⚔️ Battle Card: {competitor['name']}

    ### When They Say: "{competitor['name']} has more features"
    **Response:** "While they do offer many features, our clients often tell us that having too many features can actually slow down adoption and increase complexity. Our solution focuses on the features that drive the most value - [list key differentiators]."

    ### When They Say: "They're the market leader"
    **Response:** "You're right, they are established in the market. However, being the largest doesn't always mean being the best fit for your specific needs. Let me show you how our solution is designed specifically for companies like yours."

    ### Key Differentiators:
    """
    
    for diff in competitor['differentiators']:
        battle_card += f"• {diff}\n"
    
    battle_card += """
    ### Questions to Ask:
    • What specific features are most important to you?
    • How important is implementation speed to your project timeline?
    • What's your experience been with their customer support?
    • Are you looking for a solution that can grow with your business?
    """
    
    st.markdown(battle_card)

def generate_case_study_email(case_study: Dict):
    """Generate an email template with case study."""
    email = f"""
    **Subject:** How [Similar Company] Achieved {list(case_study['results'].values())[0]} with Our Solution

    Hi [Prospect Name],

    I thought you'd be interested in how one of our {case_study['industry']} clients addressed challenges similar to what we discussed.

    **The Situation:**
    This {case_study['company_size']} company was facing: {case_study['challenge']}

    **Our Solution:**
    We implemented {case_study['solution']}

    **The Results:**"""
    
    for metric, value in case_study['results'].items():
        metric_formatted = metric.replace('_', ' ').title()
        email += f"\n• {metric_formatted}: {value}"
    
    email += """

    I believe we could achieve similar results for [Company Name]. Would you be interested in discussing how this approach could work for your organization?

    Best regards,
    [Your Name]
    """
    
    st.markdown("### 📧 Case Study Email")
    st.code(email, language="text")

def generate_case_study_pitch(case_study: Dict):
    """Generate a pitch using the case study."""
    pitch = f"""
    ## 🎯 Case Study Pitch: {case_study['industry']} Success

    "Let me share a quick success story that's relevant to your situation...

    We worked with a {case_study['company_size']} {case_study['industry']} company that was dealing with exactly what you described: {case_study['challenge']}

    After implementing our {case_study['solution']}, they saw remarkable results:
    """
    
    for metric, value in case_study['results'].items():
        metric_formatted = metric.replace('_', ' ').title()
        pitch += f"• {metric_formatted}: {value}\n"
    
    pitch += """
    The key was [insert key success factor]. I believe we could achieve similar results for your organization.

    Would you like to see how we could adapt this approach for your specific situation?"
    """
    
    st.markdown(pitch)

def generate_custom_script(script_type: str, prospect_info: str, objectives: List[str]):
    """Generate a custom call script."""
    script = f"""
    ## 📞 {script_type} Script
    
    **Prospect:** {prospect_info or 'TBD'}
    **Objectives:** {', '.join(objectives) if objectives else 'TBD'}
    
    ### Opening (30 seconds)
    "Hi [Name], this is [Your Name] from [Company]. Thank you for taking the time to speak with me today. 
    
    I know your time is valuable, so I'll be focused and efficient. Based on our previous conversation / your inquiry, I understand you're looking into solutions for [specific area].
    
    I've prepared some questions to better understand your situation, and then I can share how we've helped similar companies address these challenges. Does that sound good?"
    
    ### Discovery Questions
    """
    
    if "Understand needs" in objectives:
        script += "• Tell me about your current process for [specific area]\n"
        script += "• What challenges are you facing with your existing approach?\n"
    
    if "Qualify budget" in objectives:
        script += "• What budget range are you considering for this initiative?\n"
        script += "• How do you typically evaluate ROI for technology investments?\n"
    
    if "Identify decision makers" in objectives:
        script += "• Who else would be involved in evaluating a solution like this?\n"
        script += "• What's your typical approval process for new technology?\n"
    
    script += """
    ### Presentation (If Appropriate)
    "Based on what you've shared, I think our solution could be a great fit. Let me show you how we've helped [similar company/industry]..."
    
    ### Next Steps
    "What questions do you have about what I've shared? What would be the best next step from your perspective?"
    """
    
    st.markdown(script)
    
    if st.button("📋 Copy Custom Script"):
        create_sales_alert("Custom script copied!", "success")

if __name__ == "__main__":
    create_sales_knowledge_interface()