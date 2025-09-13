# evaluations.py
"""
Comprehensive LLM Evaluation Script
Demonstrates advanced testing capabilities for ProArch interview
"""

from deepeval import evaluate
from deepeval.metrics import (
    AnswerRelevancyMetric, 
    FaithfulnessMetric,
    ContextualPrecisionMetric,
    HallucinationMetric
)
from deepeval.test_case import LLMTestCase
from agent import SupportTicketAgent
import json

class ComprehensiveEvaluator:
    def __init__(self):
        self.agent = SupportTicketAgent(use_pinecone=False)
        self.metrics = [
            AnswerRelevancyMetric(threshold=0.8),
            FaithfulnessMetric(threshold=0.8),
            HallucinationMetric(threshold=0.3),
        ]

    def create_evaluation_dataset(self):
        """Create evaluation test cases"""
        test_cases = [
            {
                "input": "How do I reset my password?",
                "expected_output": "To reset your password, click on 'Forgot Password' on the login page.",
                "context": ["Password reset instructions", "Login help documentation"]
            },
            {
                "input": "I need help with billing issues",
                "expected_output": "For billing inquiries, contact billing@company.com or call 1-800-BILLING.",
                "context": ["Billing contact information", "Payment support"]
            },
            {
                "input": "The application is not working",
                "expected_output": "Try restarting the application first. If problems persist, contact technical support.",
                "context": ["Technical troubleshooting steps", "Application support guide"]
            }
        ]

        return test_cases

    def run_evaluation(self):
        """Run comprehensive evaluation"""
        print("🧪 Starting Comprehensive LLM Evaluation...")

        test_cases_data = self.create_evaluation_dataset()
        test_cases = []

        for case in test_cases_data:
            # Get AI response
            result = self.agent.process_ticket(case["input"])

            # Create DeepEval test case
            test_case = LLMTestCase(
                input=case["input"],
                actual_output=result["answer"],
                expected_output=case["expected_output"],
                retrieval_context=case["context"]
            )
            test_cases.append(test_case)

        # Run evaluation
        evaluation_results = evaluate(
            test_cases=test_cases,
            metrics=self.metrics
        )

        return evaluation_results

    def generate_report(self, results):
        """Generate evaluation report"""
        print("\n📊 Evaluation Results:")
        print("=" * 50)

        for metric_name, score in results.items():
            status = "✅ PASS" if score >= 0.8 else "❌ FAIL"
            print(f"{metric_name}: {score:.3f} {status}")

        print("\n📈 Performance Summary:")
        avg_score = sum(results.values()) / len(results)
        print(f"Average Score: {avg_score:.3f}")

        if avg_score >= 0.8:
            print("🎉 System Performance: EXCELLENT")
        elif avg_score >= 0.6:
            print("⚠️ System Performance: GOOD")
        else:
            print("🔴 System Performance: NEEDS IMPROVEMENT")

if __name__ == "__main__":
    evaluator = ComprehensiveEvaluator()
    results = evaluator.run_evaluation()
    evaluator.generate_report(results)
