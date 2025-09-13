# agent_gemini.py
from dotenv import load_dotenv
import os
load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain.prompts import PromptTemplate
from langchain.chains import RetrievalQA
from langchain.memory import ConversationBufferMemory
from rag_pipeline_gemini import RAGPipelineGemini
from data_pipeline import DataPipeline
import google.generativeai as genai

class SupportTicketAgentGemini:
    def __init__(self, use_pinecone=False):
        # Setup Gemini API
        api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("Google API key not found. Please set GOOGLE_API_KEY in .env file")
        
        genai.configure(api_key=api_key)
        
        # Initialize Gemini LLM
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=api_key,
            temperature=0.1,
            convert_system_message_to_human=True
        )
        
        self.rag_pipeline = RAGPipelineGemini(use_pinecone=use_pinecone)
        self.data_pipeline = DataPipeline()
        
        # Initialize memory
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        
        self.setup_qa_chain()
    
    def setup_qa_chain(self):
        """Set up QA chain with Gemini RAG"""
        prompt_template = """
        You are an expert customer support AI agent. Use the following context to answer the customer's question.
        If you cannot find relevant information in the context, politely say so and suggest they contact human support.
        
        Context: {context}
        
        Question: {question}
        
        Guidelines:
        - Be helpful, polite, and professional
        - Provide step-by-step instructions when applicable
        - If the issue is complex, suggest escalation to human agents
        - Always prioritize customer satisfaction
        - Keep responses concise but complete
        
        Answer:"""
        
        PROMPT = PromptTemplate(
            template=prompt_template,
            input_variables=["context", "question"]
        )
        
        try:
            self.qa_chain = RetrievalQA.from_chain_type(
                llm=self.llm,
                chain_type="stuff",
                retriever=self.rag_pipeline.vector_store.as_retriever(search_kwargs={"k": 3}),
                chain_type_kwargs={"prompt": PROMPT},
                return_source_documents=True
            )
        except Exception as e:
            print(f"Warning: RAG chain setup failed: {e}")
            # Fallback to direct LLM
            self.qa_chain = None
    
    def process_ticket(self, ticket_query):
        """Process support ticket with Gemini"""
        try:
            if self.qa_chain:
                # Use RAG pipeline
                response = self.qa_chain({"query": ticket_query})
                return {
                    "answer": response["result"],
                    "source_documents": response.get("source_documents", []),
                    "confidence": self.calculate_confidence(response),
                    "suggest_escalation": self.should_escalate(response)
                }
            else:
                # Direct LLM call as fallback
                prompt = f"""
                As a customer support agent, please help with this query: {ticket_query}
                
                Provide a helpful, professional response with clear steps if applicable.
                """
                
                result = self.llm.predict(prompt)
                return {
                    "answer": result,
                    "source_documents": [],
                    "confidence": "Medium",
                    "suggest_escalation": self.should_escalate_simple(result)
                }
                
        except Exception as e:
            return {
                "answer": f"I apologize, but I'm experiencing technical difficulties: {str(e)}. Please contact human support for assistance.",
                "error": str(e),
                "suggest_escalation": True
            }
    
    def calculate_confidence(self, response):
        """Calculate confidence based on response quality"""
        if not response or not response.get("result"):
            return "Low"
            
        answer_length = len(response["result"])
        num_sources = len(response.get("source_documents", []))
        
        if num_sources >= 2 and answer_length > 50:
            return "High"
        elif num_sources >= 1 or answer_length > 30:
            return "Medium"
        else:
            return "Low"
    
    def should_escalate(self, response):
        """Determine escalation need"""
        if not response or not response.get("result"):
            return True
            
        escalation_keywords = [
            "contact human support",
            "speak to a representative",
            "complex issue", 
            "cannot find",
            "don't have information",
            "unable to help"
        ]
        
        answer_lower = response["result"].lower()
        return any(keyword in answer_lower for keyword in escalation_keywords)
    
    def should_escalate_simple(self, answer):
        """Simple escalation check"""
        escalation_keywords = [
            "contact support",
            "speak to representative",
            "cannot help",
            "don't know"
        ]
        return any(keyword in answer.lower() for keyword in escalation_keywords)
    
    def categorize_ticket(self, ticket_description):
        """Categorize tickets using Gemini"""
        try:
            categorization_prompt = f"""
            Categorize this support ticket into exactly one of these categories:
            - Technical Issue
            - Billing
            - Account Access  
            - Feature Request
            - Bug Report
            
            Ticket: {ticket_description}
            
            Response format: Just return the category name, nothing else.
            """
            
            response = self.llm.predict(categorization_prompt)
            category = response.strip()
            
            # Validate response
            valid_categories = ["Technical Issue", "Billing", "Account Access", "Feature Request", "Bug Report"]
            if category in valid_categories:
                return category
            else:
                # Fallback logic
                desc_lower = ticket_description.lower()
                if any(word in desc_lower for word in ["password", "login", "access"]):
                    return "Account Access"
                elif any(word in desc_lower for word in ["billing", "payment", "charge"]):
                    return "Billing"
                elif any(word in desc_lower for word in ["crash", "error", "technical"]):
                    return "Technical Issue"
                else:
                    return "Technical Issue"
                    
        except Exception as e:
            print(f"Categorization error: {e}")
            return "Technical Issue"

# Test function
def test_gemini_agent():
    """Test Gemini agent functionality"""
    try:
        agent = SupportTicketAgentGemini(use_pinecone=False)
        
        test_queries = [
            "How do I reset my password?",
            "I'm having billing issues with my account", 
            "The application keeps crashing when I try to login"
        ]
        
        print("🧪 Testing Gemini Agent...")
        
        for query in test_queries:
            print(f"\n📝 Query: {query}")
            result = agent.process_ticket(query)
            print(f"🤖 Response: {result['answer'][:100]}...")
            print(f"📊 Confidence: {result.get('confidence', 'Unknown')}")
            print(f"🎯 Category: {agent.categorize_ticket(query)}")
            print(f"⚠️ Escalate: {result.get('suggest_escalation', False)}")
            print("-" * 60)
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        
if __name__ == "__main__":
    test_gemini_agent()
