# main.py
"""
AI Support Ticket Automation - Main Execution Script
Run this to initialize the complete system
"""

import os
import sys
from data_pipeline import DataPipeline
from rag_pipeline import RAGPipeline
from agent import SupportTicketAgent

def setup_system():
    """Initialize the complete AI support system"""
    print("🚀 Initializing AI Support Ticket Automation System...")

    # Step 1: Setup data pipeline
    print("\n📊 Step 1: Setting up data pipeline...")
    pipeline = DataPipeline()

    # Generate mock data if no data exists
    if not os.path.exists('mock_tickets.csv'):
        print("Generating mock support ticket data...")
        pipeline.generate_mock_data(200)
        pipeline.ingest_csv('mock_tickets.csv')

    # Step 2: Initialize RAG pipeline
    print("\n🧠 Step 2: Setting up RAG knowledge base...")
    rag = RAGPipeline(use_pinecone=False)  # Use FAISS for local setup
    rag.create_knowledge_base()

    # Step 3: Test AI agent
    print("\n🤖 Step 3: Testing AI agent...")
    agent = SupportTicketAgent(use_pinecone=False)

    # Run test queries
    test_queries = [
        "How do I reset my password?",
        "I'm having billing issues",
        "The app keeps crashing"
    ]

    for query in test_queries:
        result = agent.process_ticket(query)
        print(f"Q: {query}")
        print(f"A: {result['answer'][:100]}...")
        print(f"Confidence: {result.get('confidence', 'Unknown')}")
        print("-" * 50)

    print("\n✅ System setup complete!")
    print("\n🎯 Next steps:")
    print("1. Run 'streamlit run dashboard.py' for the web interface")
    print("2. Run 'pytest test_agent.py -v' to run tests")
    print("3. Check the dashboard at http://localhost:8501")

if __name__ == "__main__":
    setup_system()
