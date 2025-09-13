# rag_pipeline_gemini.py
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
import os
from dotenv import load_dotenv

load_dotenv()

class RAGPipelineGemini:
    def __init__(self, use_pinecone=False):
        # Get API key
        api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("Google API key not found")
        
        # Use Google's embedding model
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=api_key
        )
        
        self.vector_store = None
        self.setup_faiss()  # Always use FAISS for simplicity
    
    def setup_faiss(self):
        """Initialize FAISS vector store"""
        try:
            self.vector_store = FAISS.load_local("faiss_index_gemini", self.embeddings)
            print("✅ Loaded existing FAISS index")
        except:
            # Create new empty index
            try:
                self.vector_store = FAISS.from_texts(["Welcome to support"], self.embeddings)
                print("✅ Created new FAISS index")
            except Exception as e:
                print(f"⚠️ FAISS setup failed: {e}")
                self.vector_store = None
    
    def add_documents(self, documents):
        """Add documents to vector store"""
        if not self.vector_store:
            print("❌ Vector store not initialized")
            return
            
        try:
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200
            )
            
            splits = text_splitter.split_documents(documents)
            self.vector_store.add_documents(splits)
            self.vector_store.save_local("faiss_index_gemini")
            print(f"✅ Added {len(splits)} document chunks")
        except Exception as e:
            print(f"❌ Failed to add documents: {e}")
    
    # rag_pipeline_gemini.py - WIPRO VERSION
def create_knowledge_base(self):
    """Create Wipro-specific knowledge base"""
    if not self.vector_store:
        print("❌ Cannot create knowledge base - vector store not initialized")
        return
        
    wipro_kb_documents = [
        Document(
            page_content="Wipro VPN Access: For VPN issues, check your internet connection first. Use Wipro Global Protect client. Contact NOC at noc@wipro.com or call +91-80-28440011. For new VPN setup, raise ticket with IT Security team.",
            metadata={"category": "Network & Infrastructure", "topic": "VPN"}
        ),
        Document(
            page_content="Wipro Email Support: For Outlook issues, try restarting the application. Check internet connectivity. Clear Outlook cache. For password reset, use Wipro Self Service Portal. Contact ithelpdesk@wipro.com for complex email issues.",
            metadata={"category": "IT Access & Security", "topic": "Email"}
        ),
        Document(
            page_content="Wipro Hardware Support: For laptop issues, first try restarting. Check if under warranty. Log ticket in Wipro Service Desk. Contact Asset Management at assetmgmt@wipro.com. Emergency hardware line: +91-80-WIPRO-IT.",
            metadata={"category": "Hardware & Assets", "topic": "Laptop Support"}
        ),
        Document(
            page_content="Wipro Timesheet Issues: Use TCS (Time Capture System) for timesheet submission. Contact your Project Manager for approvals. For system errors, clear browser cache. Reach payroll@wipro.com for payroll-related timesheet issues.",
            metadata={"category": "HR & Administration", "topic": "Timesheet"}
        ),
        Document(
            page_content="Wipro Software Licenses: For Microsoft Office, Adobe, or development tool licenses, contact Software Asset Management. Email: sam@wipro.com. Include business justification and project details. Standard approval time: 2-3 business days.",
            metadata={"category": "Software & Applications", "topic": "Licensing"}
        ),
        Document(
            page_content="Wipro Finance & Billing: For invoice queries, contact finance@wipro.com with project code. Expense reimbursements: Use Wipro Concur system. Travel booking: Use Wipro approved travel portal. Emergency billing: Call +91-80-FINANCE.",
            metadata={"category": "Finance & Billing", "topic": "Invoicing"}
        )
    ]
    
    try:
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
        splits = text_splitter.split_documents(wipro_kb_documents)
        self.vector_store.add_documents(splits)
        self.vector_store.save_local("wipro_faiss_index")
        print(f"✅ Wipro knowledge base created with {len(splits)} chunks")
    except Exception as e:
        print(f"❌ Failed to create Wipro knowledge base: {e}")

    
    def similarity_search(self, query, k=3):
        """Search for similar documents"""
        if not self.vector_store:
            return []
        
        try:
            return self.vector_store.similarity_search(query, k=k)
        except Exception as e:
            print(f"❌ Search failed: {e}")
            return []

# Test function
def test_rag_pipeline():
    """Test RAG pipeline with Gemini embeddings"""
    try:
        print("🧪 Testing Gemini RAG Pipeline...")
        rag = RAGPipelineGemini()
        
        # Create knowledge base
        rag.create_knowledge_base()
        
        # Test search
        test_queries = [
            "How do I reset my password?",
            "I have billing questions", 
            "The app is not working"
        ]
        
        for query in test_queries:
            print(f"\n🔍 Searching: {query}")
            results = rag.similarity_search(query, k=2)
            for i, doc in enumerate(results):
                print(f"  {i+1}. {doc.page_content[:100]}...")
                print(f"     Category: {doc.metadata.get('category', 'Unknown')}")
        
        print("\n✅ RAG Pipeline test completed")
        
    except Exception as e:
        print(f"❌ RAG test failed: {e}")

if __name__ == "__main__":
    test_rag_pipeline()
