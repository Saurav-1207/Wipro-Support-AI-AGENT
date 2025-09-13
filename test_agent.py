# test_agent.py
import pytest
from agent import SupportTicketAgent
from deepeval import assert_test
from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric
from deepeval.test_case import LLMTestCase
import pandas as pd

class TestSupportAgent:
    @classmethod
    def setup_class(cls):
        """Setup test environment"""
        cls.agent = SupportTicketAgent(use_pinecone=False)

        # Test cases for evaluation
        cls.test_cases = [
            {
                "input": "How do I reset my password?",
                "expected_category": "Account Access",
                "expected_keywords": ["password", "reset", "login"]
            },
            {
                "input": "I'm having trouble with my billing",
                "expected_category": "Billing", 
                "expected_keywords": ["billing", "payment", "invoice"]
            },
            {
                "input": "The application keeps crashing",
                "expected_category": "Technical Issue",
                "expected_keywords": ["technical", "crash", "application"]
            }
        ]

    def test_agent_response_relevancy(self):
        """Test if agent responses are relevant to queries"""
        answer_relevancy_metric = AnswerRelevancyMetric(threshold=0.7)

        for test_case in self.test_cases:
            query = test_case["input"]
            result = self.agent.process_ticket(query)

            # Create DeepEval test case
            eval_case = LLMTestCase(
                input=query,
                actual_output=result["answer"],
                retrieval_context=[doc.page_content for doc in result.get("source_documents", [])]
            )

            # Assert relevancy
            assert_test(eval_case, [answer_relevancy_metric])

    def test_ticket_categorization(self):
        """Test automatic ticket categorization"""
        for test_case in self.test_cases:
            query = test_case["input"]
            category = self.agent.categorize_ticket(query)

            # Check if categorization is reasonable
            assert category in ["Technical Issue", "Billing", "Account Access", "Feature Request", "Bug Report"]
            print(f"Query: {query} -> Category: {category}")

    def test_escalation_logic(self):
        """Test escalation decision logic"""
        complex_queries = [
            "I need to cancel my enterprise contract immediately due to legal issues",
            "There's a security breach in my account with unauthorized access"
        ]

        for query in complex_queries:
            result = self.agent.process_ticket(query)
            # Complex issues should suggest escalation
            assert result.get("suggest_escalation") == True

    def test_confidence_scoring(self):
        """Test confidence scoring mechanism"""
        simple_query = "How do I reset my password?"
        result = self.agent.process_ticket(simple_query)

        confidence = result.get("confidence")
        assert confidence in ["High", "Medium", "Low"]
        print(f"Confidence for password reset: {confidence}")

# Integration test
def test_end_to_end_workflow():
    """Test complete workflow from query to response"""
    agent = SupportTicketAgent(use_pinecone=False)

    # Test query
    query = "I can't log into my account"
    result = agent.process_ticket(query)

    # Verify response structure
    assert "answer" in result
    assert "confidence" in result
    assert "suggest_escalation" in result

    print(f"End-to-end test passed:")
    print(f"Query: {query}")
    print(f"Response: {result['answer'][:100]}...")

# Performance benchmark
def test_response_time():
    """Test agent response time"""
    import time

    agent = SupportTicketAgent(use_pinecone=False)
    query = "How do I update my billing information?"

    start_time = time.time()
    result = agent.process_ticket(query)
    end_time = time.time()

    response_time = end_time - start_time
    print(f"Response time: {response_time:.2f} seconds")

    # Assert reasonable response time (adjust based on requirements)
    assert response_time < 10.0, f"Response time {response_time:.2f}s exceeds 10 second threshold"

if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])
