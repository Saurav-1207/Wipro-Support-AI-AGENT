# mock_agent.py
import time
import random
from datetime import datetime

class MockSupportTicketAgent:
    def __init__(self, use_pinecone=False):
        # Pre-defined intelligent responses
        self.responses = {
            "password_reset": {
                "answer": "To reset your password: 1) Go to login page 2) Click 'Forgot Password' 3) Enter your email 4) Check email for reset link 5) Create new password. If you need further assistance, contact support at support@company.com.",
                "confidence": "High",
                "escalation": False
            },
            "billing": {
                "answer": "For billing inquiries: 1) Check your account dashboard for recent charges 2) Download invoices from billing section 3) Contact billing@company.com for disputes 4) Call 1-800-BILLING for urgent issues. Our billing team is available 9AM-5PM EST.",
                "confidence": "High", 
                "escalation": False
            },
            "technical_issue": {
                "answer": "For technical issues: 1) Try refreshing the page/restarting the app 2) Clear browser cache and cookies 3) Check internet connection 4) Try incognito/private mode 5) If problem persists, contact technical support with error details.",
                "confidence": "Medium",
                "escalation": False
            },
            "account_access": {
                "answer": "For account access issues: 1) Verify your username/email is correct 2) Try password reset if needed 3) Check if account is locked due to multiple login attempts 4) Contact support if you suspect unauthorized access.",
                "confidence": "High",
                "escalation": False
            },
            "complex_issue": {
                "answer": "This appears to be a complex issue that requires human expertise. I've escalated your ticket to our specialized support team. You'll receive an update within 2-4 hours. Reference ticket #" + str(random.randint(10000, 99999)),
                "confidence": "Low",
                "escalation": True
            }
        }
    
    def process_ticket(self, query):
        """Process support ticket with intelligent mock responses"""
        # Simulate processing time
        time.sleep(0.5)
        
        query_lower = query.lower()
        
        # Smart categorization based on keywords
        if any(keyword in query_lower for keyword in ["password", "login", "sign in", "access", "forgot"]):
            if any(word in query_lower for word in ["reset", "forgot", "change"]):
                response_type = "password_reset"
            else:
                response_type = "account_access"
                
        elif any(keyword in query_lower for keyword in ["billing", "payment", "invoice", "charge", "refund", "subscription"]):
            response_type = "billing"
            
        elif any(keyword in query_lower for keyword in ["error", "crash", "bug", "not working", "broken", "issue", "problem"]):
            response_type = "technical_issue"
            
        elif any(keyword in query_lower for keyword in ["cancel", "delete", "urgent", "emergency", "legal", "security breach"]):
            response_type = "complex_issue"
            
        else:
            # Default technical response
            response_type = "technical_issue"
        
        response_data = self.responses[response_type]
        
        return {
            "answer": response_data["answer"],
            "confidence": response_data["confidence"],
            "suggest_escalation": response_data["escalation"],
            "source_documents": []  # Mock empty for compatibility
        }
    
    def categorize_ticket(self, description):
        """Categorize tickets based on content"""
        desc_lower = description.lower()
        
        if any(keyword in desc_lower for keyword in ["password", "login", "sign in", "access"]):
            return "Account Access"
        elif any(keyword in desc_lower for keyword in ["billing", "payment", "invoice", "charge"]):
            return "Billing"
        elif any(keyword in desc_lower for keyword in ["error", "crash", "bug", "technical"]):
            return "Technical Issue"
        elif any(keyword in desc_lower for keyword in ["feature", "request", "enhancement"]):
            return "Feature Request"
        elif any(keyword in desc_lower for keyword in ["bug", "broken", "issue"]):
            return "Bug Report"
        else:
            return "General Inquiry"

class MockRAGPipeline:
    def __init__(self, use_pinecone=True):
        self.knowledge_base = [
            "Password reset instructions: Click 'Forgot Password' on login page",
            "Billing contact: billing@company.com or 1-800-BILLING", 
            "Technical support: Try restarting first, then contact support",
            "Account access: Verify credentials, check for account lockout",
            "Feature requests: Submit via feedback.company.com"
        ]
    
    def create_knowledge_base(self):
        print("✅ Mock knowledge base created with 5 documents")
    
    def similarity_search(self, query, k=3):
        # Return mock relevant documents
        return [{"page_content": doc, "metadata": {"category": "support"}} 
                for doc in self.knowledge_base[:k]]
