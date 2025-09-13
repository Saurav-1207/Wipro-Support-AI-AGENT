# dashboard.py - WIPRO INTERNSHIP PROJECT VERSION
from dotenv import load_dotenv
load_dotenv()

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from data_pipeline import DataPipeline
from agent_gemini import SupportTicketAgentGemini
import sqlite3
import os
import time
import random

class WiproSupportDashboard:
    def __init__(self):
        self.data_pipeline = DataPipeline()
        
        # Initialize agent with error handling
        self.agent = None
        self.demo_mode = False
        self.init_agent()
    
    def init_agent(self):
        """Initialize agent with proper error handling"""
        try:
            api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
            if api_key:
                self.agent = SupportTicketAgentGemini(use_pinecone=False)
                st.sidebar.success("🤖 **WIPRO AI AGENT** - Digital Assistant Ready")
            else:
                raise ValueError("No API key found")
                
        except Exception as e:
            st.sidebar.warning("⚠️ **DEMO MODE** - Wipro AI Assistant Simulation")
            st.sidebar.caption(f"Status: {str(e)}")
            self.demo_mode = True
            # Create mock agent
            self.agent = self.create_wipro_mock_agent()
    
    def create_wipro_mock_agent(self):
        """Create Wipro-specific mock agent"""
        class WiproMockAgent:
            def process_ticket(self, query):
                # Wipro-specific mock responses
                query_lower = query.lower()
                
                if "password" in query_lower or "login" in query_lower:
                    answer = "For Wipro account password reset: 1) Visit Wipro Employee Portal 2) Click 'Forgot Password' 3) Enter your Wipro email ID 4) Check your Wipro email for reset instructions 5) Contact IT Helpdesk at ithelpdesk@wipro.com for further assistance"
                    confidence = "High"
                elif "billing" in query_lower or "payment" in query_lower or "invoice" in query_lower:
                    answer = "For billing and invoice queries: 1) Contact Wipro Finance team at finance@wipro.com 2) Call +91-80-28440011 3) Provide your project code and client details 4) For urgent billing issues, escalate to your Delivery Manager"
                    confidence = "High"
                elif "vpn" in query_lower or "network" in query_lower or "connectivity" in query_lower:
                    answer = "For Wipro VPN and network issues: 1) Try disconnecting and reconnecting VPN 2) Check your internet connection 3) Clear browser cache 4) Contact Network Operations Center (NOC) at noc@wipro.com 5) For urgent issues, call NOC helpline"
                    confidence = "Medium"
                elif "leave" in query_lower or "timesheet" in query_lower:
                    answer = "For leave and timesheet queries: 1) Use Wipro HR Portal for leave applications 2) Submit timesheets through TCS (Time Capture System) 3) Contact your Project Manager for approvals 4) Reach HR at hr.helpdesk@wipro.com for policy questions"
                    confidence = "High"
                elif "laptop" in query_lower or "hardware" in query_lower:
                    answer = "For Wipro laptop and hardware issues: 1) Log ticket in Wipro Service Desk 2) Contact Asset Management at assetmgmt@wipro.com 3) For urgent hardware failures, call IT emergency line 4) Backup your data before reporting hardware issues"
                    confidence = "Medium"
                else:
                    answer = f"Thank you for contacting Wipro IT Support regarding '{query}'. This query will be routed to the appropriate Wipro support team. In production, this would be powered by Wipro's AI-driven service management platform."
                    confidence = "Demo"
                
                return {
                    "answer": answer,
                    "confidence": confidence,
                    "suggest_escalation": confidence == "Low"
                }
            
            def categorize_ticket(self, desc):
                desc_lower = desc.lower()
                if any(word in desc_lower for word in ["password", "login", "access", "account"]):
                    return "IT Access & Security"
                elif any(word in desc_lower for word in ["billing", "payment", "invoice", "finance"]):
                    return "Finance & Billing"
                elif any(word in desc_lower for word in ["vpn", "network", "connectivity", "internet"]):
                    return "Network & Infrastructure"
                elif any(word in desc_lower for word in ["laptop", "hardware", "desktop", "mouse", "keyboard"]):
                    return "Hardware & Assets"
                elif any(word in desc_lower for word in ["leave", "timesheet", "hr", "payroll"]):
                    return "HR & Administration"
                elif any(word in desc_lower for word in ["software", "application", "tool", "license"]):
                    return "Software & Applications"
                else:
                    return "General IT Support"
        
        return WiproMockAgent()
    
    def show_professional_success(self, message, ticket_id=None, show_metrics=False):
        """Show professional success notification"""
        st.success(message)
        
        if ticket_id:
            # Show toast notification
            st.toast(f"🎫 Wipro Ticket {ticket_id} created!", icon="✅")
            
            if show_metrics:
                # Show completion metrics
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("✅ Status", "Active", delta="New")
                with col2:
                    st.metric("🎫 Wipro Ticket ID", ticket_id, delta="Created")
    
    def create_sample_data(self):
        """Create Wipro-specific sample data"""
        sample_data = []
        categories = ['IT Access & Security', 'Finance & Billing', 'Network & Infrastructure', 'Hardware & Assets', 'HR & Administration', 'Software & Applications']
        priorities = ['Low', 'Medium', 'High', 'Critical']
        statuses = ['Open', 'In Progress', 'Resolved', 'Closed']
        
        wipro_issues = [
            "VPN connection issues for client project",
            "Laptop performance slow during video calls",
            "Unable to access Wipro employee portal",
            "Timesheet submission error in TCS",
            "Request for Microsoft Office license",
            "WiFi connectivity issues in Wipro office",
            "Password reset for domain account",
            "Hardware replacement request for faulty mouse",
            "Invoice query for Q3 billing cycle",
            "Leave application not reflecting in system"
        ]
        
        for i in range(50):
            sample_data.append({
                'ticket_id': f'WIP-{2000 + i}',
                'title': random.choice(wipro_issues) if i < len(wipro_issues) else f'Wipro Support Request {i+1}',
                'description': f'Employee support ticket for Wipro internal systems - Issue #{i+1}',
                'category': random.choice(categories),
                'priority': random.choice(priorities),
                'status': random.choice(statuses),
                'created_date': datetime.now() - timedelta(days=random.randint(0, 30)),
                'customer_id': f'WIP-EMP-{random.randint(100000, 999999)}'
            })
        
        return pd.DataFrame(sample_data)
    
    def load_ticket_data(self):
        """Load ticket data from database with proper error handling"""
        try:
            conn = sqlite3.connect('wipro_support_tickets.db')
            df = pd.read_sql_query("SELECT * FROM support_tickets ORDER BY created_date DESC", conn)
            conn.close()
            
            # Handle different datetime formats properly
            if 'created_date' in df.columns and not df.empty:
                try:
                    df['created_date'] = pd.to_datetime(df['created_date'], format='mixed', errors='coerce')
                except:
                    try:
                        df['created_date'] = pd.to_datetime(df['created_date'], format='ISO8601', errors='coerce')
                    except:
                        df['created_date'] = pd.to_datetime(df['created_date'], errors='coerce')
            
            return df
            
        except Exception as e:
            st.info(f"Loading Wipro demo data: {e}")
            return self.create_sample_data()
    
    def get_next_available_ticket_id(self):
        """Get the next available Wipro ticket ID"""
        try:
            conn = sqlite3.connect('wipro_support_tickets.db')
            cursor = conn.cursor()
            
            cursor.execute("SELECT ticket_id FROM support_tickets WHERE ticket_id LIKE 'WIP-%' ORDER BY ticket_id DESC LIMIT 1")
            result = cursor.fetchone()
            
            if result:
                last_id = result[0]
                if '-' in last_id:
                    try:
                        last_num = int(last_id.split('-')[1])
                        next_num = last_num + 1
                    except:
                        next_num = random.randint(10000, 99999)
                else:
                    next_num = random.randint(10000, 99999)
            else:
                next_num = 5000  # Start Wipro tickets from 5000
            
            conn.close()
            return next_num
            
        except Exception as e:
            return random.randint(10000, 99999)
    
    def clear_and_generate_data(self):
        """Clear and generate fresh Wipro sample data"""
        try:
            conn = sqlite3.connect('wipro_support_tickets.db')
            cursor = conn.cursor()
            cursor.execute("DELETE FROM support_tickets")
            conn.commit()
            conn.close()
            
            # Generate fresh Wipro data
            pipeline = DataPipeline()
            pipeline.generate_mock_data(150)  # More tickets for Wipro scale
            pipeline.ingest_csv('mock_tickets.csv')
            
        except Exception as e:
            raise Exception(f"Failed to generate Wipro data: {e}")

    def add_unique_sample_data(self):
        """Add additional Wipro sample data"""
        try:
            categories = ['IT Access & Security', 'Finance & Billing', 'Network & Infrastructure', 'Hardware & Assets', 'HR & Administration', 'Software & Applications']
            priorities = ['Low', 'Medium', 'High', 'Critical']
            statuses = ['Open', 'In Progress', 'Resolved', 'Closed']
            
            next_id = self.get_next_available_ticket_id()
            
            conn = sqlite3.connect('wipro_support_tickets.db')
            cursor = conn.cursor()
            
            wipro_ticket_types = [
                "Wipro VPN access for remote work",
                "Employee onboarding system access",  
                "Wipro email configuration issues",
                "Project management tool access request",
                "Wipro learning portal login problems",
                "Client system VPN connectivity",
                "Wipro office WiFi authentication",
                "Desktop replacement for hardware upgrade",
                "Software license renewal for development tools",
                "Wipro timesheet system performance issues"
            ]
            
            # Generate 25 additional Wipro tickets
            for i in range(25):
                ticket_id = f'WIP-{next_id + i}'
                title = wipro_ticket_types[i % len(wipro_ticket_types)]
                description = f'Wipro employee support request: {title} - Internal IT ticket #{i+1}'
                category = random.choice(categories)
                priority = random.choice(priorities)
                status = random.choice(statuses)
                created_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                customer_id = f'WIP-EMP-{random.randint(100000, 999999)}'
                
                cursor.execute("""
                    INSERT INTO support_tickets 
                    (ticket_id, title, description, category, priority, status, created_date, customer_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (ticket_id, title, description, category, priority, status, created_date, customer_id))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            raise Exception(f"Failed to add Wipro data: {e}")

    def clear_all_data(self):
        """Clear all Wipro data"""
        try:
            conn = sqlite3.connect('wipro_support_tickets.db')
            cursor = conn.cursor()
            cursor.execute("DELETE FROM support_tickets")
            conn.commit()
            conn.close()
            
        except Exception as e:
            raise Exception(f"Failed to clear Wipro data: {e}")
    
    def create_metrics(self, df):
        """Create Wipro-specific metrics"""
        if df.empty:
            st.warning("No Wipro support data available. Use Data Management to generate sample tickets.")
            return
            
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_tickets = len(df)
            st.metric("Total Wipro Tickets", total_tickets)
        
        with col2:
            if 'status' in df.columns:
                resolved_tickets = len(df[df['status'] == 'Resolved'])
            else:
                resolved_tickets = 0
            st.metric("Resolved", resolved_tickets)
        
        with col3:
            if total_tickets > 0:
                resolution_rate = f"{(resolved_tickets/total_tickets)*100:.1f}%"
            else:
                resolution_rate = "0%"
            st.metric("Resolution SLA", resolution_rate)
        
        with col4:
            ai_handled = int(total_tickets * 0.42)  # Higher for Wipro's AI maturity
            st.metric("AI Automated", ai_handled, f"{(ai_handled/total_tickets)*100:.0f}%" if total_tickets > 0 else "0%")
    
    def create_charts(self, df):
        """Create Wipro-specific analytics charts"""
        if df.empty:
            st.info("No Wipro data available for analytics. Generate sample data to see insights.")
            return
            
        col1, col2 = st.columns(2)
        
        with col1:
            if 'category' in df.columns:
                st.subheader("📊 Wipro Support Categories")
                category_counts = df['category'].value_counts()
                fig_category = px.bar(
                    x=category_counts.values,
                    y=category_counts.index,
                    orientation='h',
                    title="Wipro IT Support Tickets by Category",
                    color=category_counts.values,
                    color_continuous_scale="blues"  # Wipro blue theme
                )
                fig_category.update_layout(height=400)
                st.plotly_chart(fig_category, use_container_width=True)
        
        with col2:
            if 'status' in df.columns:
                st.subheader("🎯 Wipro Ticket Status")
                status_counts = df['status'].value_counts()
                fig_status = px.pie(
                    values=status_counts.values,
                    names=status_counts.index,
                    title="Wipro Support Ticket Status Distribution",
                    color_discrete_sequence=px.colors.qualitative.Set3
                )
                fig_status.update_layout(height=400)
                st.plotly_chart(fig_status, use_container_width=True)
        
        if 'priority' in df.columns:
            st.subheader("📈 Wipro Priority Analysis")
            priority_counts = df['priority'].value_counts()
            fig_priority = px.bar(
                x=priority_counts.index,
                y=priority_counts.values,
                title="Wipro Support Tickets by Priority Level",
                color=priority_counts.values,
                color_continuous_scale="reds"
            )
            st.plotly_chart(fig_priority, use_container_width=True)
    
    def save_test_as_ticket(self, query, ai_result):
        """Save test query as Wipro ticket"""
        try:
            next_id = self.get_next_available_ticket_id()
            
            ticket_data = {
                'ticket_id': f'WIP-{next_id}',
                'title': f'AI Test Query: {query[:50]}...' if len(query) > 50 else f'AI Test: {query}',
                'description': f'Wipro AI Assistant test query: {query}',
                'category': self.agent.categorize_ticket(query) if hasattr(self.agent, 'categorize_ticket') else 'General IT Support',
                'priority': 'Medium',
                'status': 'AI Processed' if not ai_result.get('suggest_escalation') else 'Pending Review',
                'created_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'customer_id': f'WIP-TEST-{random.randint(100000, 999999)}'
            }
            
            conn = sqlite3.connect('wipro_support_tickets.db')
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO support_tickets 
                (ticket_id, title, description, category, priority, status, created_date, customer_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                ticket_data['ticket_id'],
                ticket_data['title'], 
                ticket_data['description'],
                ticket_data['category'],
                ticket_data['priority'],
                ticket_data['status'],
                ticket_data['created_date'],
                ticket_data['customer_id']
            ))
            
            conn.commit()
            conn.close()
            
            return ticket_data['ticket_id']
            
        except Exception as e:
            st.error(f"❌ Error creating Wipro ticket: {e}")
            return None
    
    def ai_testing_interface(self):
        """Wipro AI Assistant testing interface"""
        st.subheader("🤖 Test Wipro AI Assistant")
        
        if 'test_count' not in st.session_state:
            st.session_state.test_count = 0
        
        if self.demo_mode:
            st.info("🎭 **Wipro Demo Mode** - Simulated responses based on Wipro's common support scenarios")
        else:
            st.info("🚀 **Live Wipro AI** - Connected to Gemini-powered intelligent assistant")
        
        save_as_ticket = st.checkbox("💾 Create actual Wipro support ticket", value=False, 
                                   help="Save this test as a real ticket in Wipro's support system")
        
        if save_as_ticket:
            st.warning("⚠️ This will create a real ticket in Wipro's support database!")
        
        user_query = st.text_area(
            "Enter your Wipro support query:",
            placeholder="e.g., Unable to connect to Wipro VPN from home",
            height=100
        )
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            test_button = st.button("🚀 Get Wipro AI Response", type="primary")
        
        with col2:
            wipro_sample_queries = [
                "Unable to connect to Wipro VPN from home",
                "Timesheet submission error in TCS system", 
                "Laptop running slow during client calls",
                "Password reset for Wipro domain account",
                "Request for Microsoft Office license renewal",
                "WiFi authentication issues in Wipro office",
                "Unable to access client project folder",
                "Invoice query for current billing cycle"
            ]
            
            selected_sample = st.selectbox("📋 Try Wipro scenarios:", [""] + wipro_sample_queries)
            if selected_sample:
                user_query = selected_sample
        
        if test_button and user_query:
            with st.spinner("🔄 Wipro AI Assistant processing..."):
                start_time = time.time()
                result = self.agent.process_ticket(user_query)
                response_time = time.time() - start_time
                
                st.session_state.test_count += 1
                
                ticket_id = None
                if save_as_ticket:
                    ticket_id = self.save_test_as_ticket(user_query, result)
                    if ticket_id:
                        self.show_professional_success(f"Wipro support ticket created: {ticket_id}", ticket_id)
                
            st.success("✅ Wipro AI Assistant Response Generated!")
            
            st.markdown("### 💬 Wipro AI Response:")
            st.write(result['answer'])
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                confidence = result.get('confidence', 'Unknown')
                if confidence == 'High':
                    st.success(f"🎯 Confidence: {confidence}")
                elif confidence == 'Medium':
                    st.warning(f"⚡ Confidence: {confidence}")
                elif confidence == 'Demo':
                    st.info(f"🎭 Wipro Demo: {confidence}")
                else:
                    st.error(f"⚠️ Confidence: {confidence}")
            
            with col2:
                escalate = result.get('suggest_escalation', False)
                if escalate:
                    st.warning("🆘 Escalate to Wipro Specialist")
                else:
                    st.success("✅ AI Resolved")
            
            with col3:
                st.metric("⏱️ Response Time", f"{response_time:.2f}s")
            
            if hasattr(self.agent, 'categorize_ticket'):
                category = self.agent.categorize_ticket(user_query)
                st.info(f"📂 **Wipro Category:** {category}")
            
            st.caption(f"🧪 Wipro AI tests run this session: {st.session_state.test_count}")
            
            if save_as_ticket and ticket_id:
                st.info(f"🎫 **Wipro Ticket:** {ticket_id} | Refresh dashboard to see updated metrics!")
    
    def create_new_ticket(self, title, description, category, priority, status, employee_id):
        """Create new Wipro support ticket"""
        try:
            next_id = self.get_next_available_ticket_id()
            ticket_id = f'WIP-{next_id}'
            created_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            if not employee_id:
                employee_id = f'WIP-EMP-{random.randint(100000, 999999)}'
            
            conn = sqlite3.connect('wipro_support_tickets.db')
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO support_tickets 
                (ticket_id, title, description, category, priority, status, created_date, customer_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (ticket_id, title, description, category, priority, status, created_date, employee_id))
            
            conn.commit()
            conn.close()
            
            return ticket_id
            
        except Exception as e:
            st.error(f"❌ Error creating Wipro ticket: {e}")
            return None
    
    def ticket_creation_interface(self):
        """Wipro ticket creation interface"""
        st.subheader("🎫 Create Wipro Support Ticket")
        
        st.info("💡 Create support tickets for Wipro employees and internal systems.")
        
        with st.form("wipro_ticket_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            
            with col1:
                title = st.text_input("Issue Title *", placeholder="Brief description of the Wipro support issue")
                category = st.selectbox("Wipro Category *", 
                    ["IT Access & Security", "Finance & Billing", "Network & Infrastructure", "Hardware & Assets", "HR & Administration", "Software & Applications"])
                priority = st.selectbox("Priority", ["Low", "Medium", "High", "Critical"])
            
            with col2:
                employee_id = st.text_input("Wipro Employee ID", placeholder="WIP-EMP-123456 (optional)")
                status = st.selectbox("Status", ["Open", "In Progress", "Resolved", "Closed"])
            
            description = st.text_area("Description *", placeholder="Detailed description of the Wipro support issue...", height=150)
            
            submit_button = st.form_submit_button("🎫 Create Wipro Ticket", type="primary")
            
            if submit_button:
                if not title:
                    st.error("❌ Please enter an issue title")
                elif not description:
                    st.error("❌ Please enter a description") 
                else:
                    ticket_id = self.create_new_ticket(title, description, category, priority, status, employee_id)
                    if ticket_id:
                        self.show_professional_success(f"Wipro support ticket created: {ticket_id}", ticket_id, show_metrics=True)
                        st.info("🔄 Check the Overview tab to see your new Wipro ticket!")
                        
        # Wipro quick create buttons
        st.subheader("⚡ Wipro Quick Templates")
        st.caption("Create common Wipro support tickets instantly:")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🔐 VPN Access Issue"):
                ticket_id = self.create_new_ticket(
                    "Wipro VPN Connection Problems",
                    "Employee unable to connect to Wipro VPN for remote work access",
                    "Network & Infrastructure",
                    "High",
                    "Open",
                    ""
                )
                if ticket_id:
                    st.success(f"✅ Created: {ticket_id}")
                    st.toast("Wipro VPN ticket created!", icon="🔐")
        
        with col2:
            if st.button("💻 Hardware Request"):
                ticket_id = self.create_new_ticket(
                    "Wipro Hardware Replacement Request",
                    "Employee laptop/desktop hardware replacement or upgrade request",
                    "Hardware & Assets",
                    "Medium",
                    "Open",
                    ""
                )
                if ticket_id:
                    st.success(f"✅ Created: {ticket_id}")
                    st.toast("Hardware request created!", icon="💻")
        
        with col3:
            if st.button("📧 Email Issues"):
                ticket_id = self.create_new_ticket(
                    "Wipro Email System Issues",
                    "Employee experiencing problems with Wipro email system access",
                    "IT Access & Security",
                    "Medium",
                    "Open",
                    ""
                )
                if ticket_id:
                    st.success(f"✅ Created: {ticket_id}")
                    st.toast("Email support ticket created!", icon="📧")
    
    def run_dashboard(self):
        """Main Wipro dashboard"""
        st.set_page_config(
            page_title="Wipro AI Support Dashboard",
            page_icon="🏢",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        # Wipro-themed header
        current_time = datetime.now().strftime("%H:%M:%S")
        st.title("🏢 Wipro AI Support Ticket Automation")
        st.caption(f"Wipro Internal IT Support System | Last updated: {current_time}")
        
        # Add Wipro branding info
        st.sidebar.markdown("---")
        st.sidebar.markdown("**🏢 Wipro Limited**")
        st.sidebar.markdown("*Digital Transformation & AI Services*")
        st.sidebar.markdown("**Internship Project 2025**")
        st.sidebar.markdown("---")
        
        # Sidebar controls
        st.sidebar.title("🔧 System Controls")
        
        if st.sidebar.button("🔄 Refresh Wipro Data", key="refresh"):
            st.rerun()
        
        # Navigation
        st.sidebar.title("📋 Wipro Modules")
        page = st.sidebar.radio(
            "Select module:",
            ["🏠 Dashboard", "📊 Analytics", "🤖 AI Assistant", "🎫 Create Ticket", "🗄️ Data Management"],
            index=0
        )
        
        # Load Wipro data
        with st.spinner("📊 Loading Wipro support data..."):
            df = self.load_ticket_data()
        
        # Route to pages
        if page == "🏠 Dashboard":
            st.header("📈 Wipro Support Dashboard Overview")
            self.create_metrics(df)
            
            if not df.empty:
                st.subheader("📋 Recent Wipro Support Tickets")
                display_df = df.head(10).copy()
                if 'created_date' in display_df.columns:
                    display_df['created_date'] = display_df['created_date'].dt.strftime('%Y-%m-%d %H:%M:%S')
                st.dataframe(display_df, use_container_width=True)
            
            st.info("💡 **Wipro Tip:** Click 'Refresh Wipro Data' after creating tickets to see updated metrics!")
        
        elif page == "📊 Analytics":
            st.header("📊 Wipro Support Analytics")
            self.create_charts(df)
            
            if not df.empty:
                st.subheader("📈 Wipro Performance Insights")
                col1, col2 = st.columns(2)
                with col1:
                    avg_resolution = "2.3 days"  # Wipro SLA
                    st.metric("Avg Resolution Time", avg_resolution, delta="-0.5 days")
                with col2:
                    sla_compliance = "94.2%"  # Wipro target
                    st.metric("SLA Compliance", sla_compliance, delta="+2.1%")
        
        elif page == "🤖 AI Assistant":
            st.header("🤖 Wipro AI Support Assistant")
            self.ai_testing_interface()
        
        elif page == "🎫 Create Ticket":
            st.header("🎫 Wipro Ticket Management")
            self.ticket_creation_interface()
        
        elif page == "🗄️ Data Management":
            st.header("🗄️ Wipro Data Management")
            
            if not df.empty:
                st.subheader("📊 Wipro System Statistics")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Wipro Tickets", len(df))
                with col2:
                    if 'created_date' in df.columns:
                        try:
                            latest_date = df['created_date'].max()
                            st.metric("Latest Activity", latest_date.strftime("%Y-%m-%d %H:%M"))
                        except:
                            st.metric("Latest Activity", "N/A")
                with col3:
                    unique_tickets = df['ticket_id'].nunique() if 'ticket_id' in df.columns else 0
                    st.metric("Unique IDs", unique_tickets)
            
            st.subheader("🔧 Wipro Database Operations")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("🎲 Generate Wipro Sample Data", type="primary"):
                    if st.button("⚠️ Confirm: Generate fresh Wipro data", key="confirm_clear"):
                        try:
                            with st.spinner("🔄 Generating Wipro support data..."):
                                self.clear_and_generate_data()
                            st.success("✅ Fresh Wipro data generated!")
                            st.toast("150 Wipro tickets created!", icon="🎲")
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ Error: {e}")
            
            with col2:
                if st.button("➕ Add More Wipro Data"):
                    try:
                        with st.spinner("➕ Adding Wipro tickets..."):
                            self.add_unique_sample_data()
                        st.success("✅ 25 additional Wipro tickets added!")
                        st.toast("Wipro data expanded!", icon="➕")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error: {e}")
            
            with col3:
                if st.button("🗑️ Clear Wipro Data"):
                    if st.button("⚠️ Confirm: Clear all Wipro data", key="confirm_delete"):
                        try:
                            with st.spinner("🗑️ Clearing Wipro database..."):
                                self.clear_all_data()
                            st.success("✅ Wipro data cleared!")
                            st.toast("Database reset!", icon="🗑️")
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ Error: {e}")

if __name__ == "__main__":
    dashboard = WiproSupportDashboard()
    dashboard.run_dashboard()
