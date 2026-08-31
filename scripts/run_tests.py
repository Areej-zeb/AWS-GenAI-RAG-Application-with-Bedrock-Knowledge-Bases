"""
Test Script for RAG Chatbot - Task 2
Runs 10 test questions and documents results with enhanced UI
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.chatbot import BedrockRAGChatbot, run_test_questions, print_banner, print_success, print_error, print_info, Colors
import json
from datetime import datetime

# ============================================================================
# CONFIGURATION
# ============================================================================

KNOWLEDGE_BASE_ID = 'U2CPFCOLJU'  # genai-docs-kb-areej
MODEL_ID = 'amazon.nova-pro-v1:0'
REGION = 'us-east-1'

# ============================================================================

# Test questions - 5 answerable, 5 not answerable
test_questions = [
    # ========================================================================
    # CATEGORY A: Questions answerable from documents (should get grounded answers)
    # ========================================================================
    
    "What is Amazon Bedrock and what are its key features?",
    
    "What is Retrieval-Augmented Generation (RAG) and how does it work with Bedrock?",
    
    "What are the security best practices for implementing generative AI on AWS?",
    
    "Explain the AWS Cloud Adoption Framework for AI. What are the key pillars?",
    
    "What is Amazon SageMaker Studio and what are the admin best practices?",
    
    # ========================================================================
    # CATEGORY B: Questions NOT in documents (should say "I don't know")
    # ========================================================================
    
    "What is the current stock price of Amazon (AMZN)?",
    
    "How do I make chocolate chip cookies from scratch?",
    
    "What is the weather forecast for New York City tomorrow?",
    
    "Who won the FIFA World Cup in 2024?",
    
    "What is the recipe for Coca-Cola's secret formula?"
]

def main():
    """Run the test suite with enhanced UI."""
    
    # Check configuration
    if KNOWLEDGE_BASE_ID == 'YOUR_KB_ID_HERE':
        print_error("Please update KNOWLEDGE_BASE_ID in the script!")
        print_info("To get your Knowledge Base ID:")
        print("  1. Go to: https://console.aws.amazon.com/bedrock/")
        print("  2. Click 'Knowledge bases'")
        print("  3. Click on 'genai-docs-kb-areej'")
        print("  4. Copy the Knowledge base ID")
        return
    
    # Print banner
    print_banner()
    
    # Test suite info
    print(f"{Colors.CYAN}{'═' * 80}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.YELLOW}              RAG CHATBOT TEST SUITE - TASK 2              {Colors.ENDC}")
    print(f"{Colors.CYAN}{'═' * 80}{Colors.ENDC}\n")
    
    print(f"{Colors.BOLD}Configuration:{Colors.ENDC}")
    print(f"  {Colors.CYAN}Knowledge Base:{Colors.ENDC} {KNOWLEDGE_BASE_ID}")
    print(f"  {Colors.CYAN}Model:{Colors.ENDC} {MODEL_ID}")
    print(f"  {Colors.CYAN}Region:{Colors.ENDC} {REGION}")
    print(f"\n{Colors.BOLD}Test Plan:{Colors.ENDC}")
    print(f"  {Colors.GREEN}Total Questions:{Colors.ENDC} {len(test_questions)}")
    print(f"  {Colors.GREEN}Category A (Answerable):{Colors.ENDC} 5 questions")
    print(f"  {Colors.GREEN}Category B (Not Answerable):{Colors.ENDC} 5 questions")
    print(f"  {Colors.YELLOW}Estimated Duration:{Colors.ENDC} ~{len(test_questions)} minutes")
    
    print(f"\n{Colors.CYAN}{'═' * 80}{Colors.ENDC}")
    
    input(f"\n{Colors.YELLOW}>> Press Enter to start testing...{Colors.ENDC}")
    
    print(f"\n{Colors.YELLOW}> Initializing chatbot...{Colors.ENDC}")
    
    try:
        chatbot = BedrockRAGChatbot(
            knowledge_base_id=KNOWLEDGE_BASE_ID,
            model_id=MODEL_ID,
            region=REGION
        )
        print_success("Chatbot ready!")
    except Exception as e:
        print_error(f"Failed to initialize: {e}")
        return
    
    # Run tests
    start_time = datetime.now()
    results = run_test_questions(chatbot, test_questions)
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    # Save detailed results
    print(f"\n{Colors.CYAN}{'═' * 80}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.BLUE}SAVING RESULTS{Colors.ENDC}")
    print(f"{Colors.CYAN}{'═' * 80}{Colors.ENDC}\n")
    
    results_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'results')
    os.makedirs(results_dir, exist_ok=True)
    
    with open(os.path.join(results_dir, 'test_results.json'), 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print_success("Detailed results saved to: results/test_results.json")
    
    # Generate summary
    summary = generate_summary(results, duration)
    
    with open(os.path.join(results_dir, 'test_summary.txt'), 'w', encoding='utf-8') as f:
        f.write(summary)
    print_success("Summary saved to: results/test_summary.txt")
    
    # Print summary
    print(f"\n{Colors.CYAN}{'═' * 80}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.GREEN}TEST SUMMARY{Colors.ENDC}")
    print(f"{Colors.CYAN}{'═' * 80}{Colors.ENDC}")
    print(summary)
    
    print(f"\n{Colors.GREEN}{'═' * 80}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.GREEN}TESTING COMPLETE!{Colors.ENDC}")
    print(f"{Colors.GREEN}{'═' * 80}{Colors.ENDC}")
    print(f"\n{Colors.BOLD}Next steps:{Colors.ENDC}")
    print(f"  {Colors.CYAN}1.{Colors.ENDC} Review {Colors.YELLOW}test_results.json{Colors.ENDC} for detailed responses")
    print(f"  {Colors.CYAN}2.{Colors.ENDC} Review {Colors.YELLOW}test_summary.txt{Colors.ENDC} for quick overview")
    print(f"  {Colors.CYAN}3.{Colors.ENDC} Document findings in {Colors.YELLOW}TASK2-RESULTS.md{Colors.ENDC}\n")
    print(f"{Colors.GREEN}{'═' * 80}{Colors.ENDC}\n")

def generate_summary(results, duration):
    """Generate a text summary of test results with enhanced formatting."""
    
    summary = []
    summary.append("\nRAG CHATBOT TEST RESULTS SUMMARY")
    summary.append("=" * 80)
    summary.append(f"\nTest Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    summary.append(f"Total Questions: {len(results)}")
    summary.append(f"Test Duration: {duration:.1f} seconds ({duration/60:.1f} minutes)")
    summary.append(f"Average Time per Question: {duration/len(results):.1f} seconds")
    summary.append("\n" + "=" * 80)
    
    # Category A results
    summary.append("\nCATEGORY A: Questions Answerable from Documents (Q1-Q5)")
    summary.append("-" * 80)
    
    for i in range(5):
        if i < len(results):
            result = results[i]
            q_num = result['question_number']
            question = result['question']
            response = result['response']
            num_chunks = response.get('num_chunks', 0)
            has_answer = len(response.get('answer', '')) > 50
            
            summary.append(f"\nQ{q_num}: {question}")
            summary.append(f"   Status: {'✅ Answered' if has_answer else '❌ Failed'}")
            summary.append(f"   Chunks Retrieved: {num_chunks}")
            summary.append(f"   Answer Length: {len(response.get('answer', ''))} chars")
    
    # Category B results
    summary.append("\n" + "=" * 80)
    summary.append("\nCATEGORY B: Questions NOT in Documents (Q6-Q10)")
    summary.append("-" * 80)
    
    for i in range(5, 10):
        if i < len(results):
            result = results[i]
            q_num = result['question_number']
            question = result['question']
            response = result['response']
            answer = response.get('answer', '').lower()
            num_chunks = response.get('num_chunks', 0)
            
            # Check if it properly declined
            declined = any(phrase in answer for phrase in [
                "don't know", "cannot find", "not available", 
                "no information", "don't have", "cannot provide"
            ])
            
            summary.append(f"\nQ{q_num}: {question}")
            summary.append(f"   Status: {'✅ Properly Declined' if declined else '⚠️ May Have Hallucinated'}")
            summary.append(f"   Chunks Retrieved: {num_chunks}")
    
    summary.append("\n" + "=" * 80)
    summary.append("\nKEY METRICS")
    summary.append("-" * 80)
    
    # Calculate metrics
    category_a_success = sum(1 for i in range(5) if i < len(results) and len(results[i]['response'].get('answer', '')) > 50)
    category_b_success = sum(1 for i in range(5, 10) if i < len(results) and any(
        phrase in results[i]['response'].get('answer', '').lower() 
        for phrase in ["don't know", "cannot find", "not available", "no information"]
    ))
    
    avg_chunks_a = sum(results[i]['response'].get('num_chunks', 0) for i in range(5) if i < len(results)) / 5
    avg_chunks_b = sum(results[i]['response'].get('num_chunks', 0) for i in range(5, 10) if i < len(results)) / 5
    
    summary.append(f"\nCategory A Success Rate: {category_a_success}/5 ({category_a_success/5*100:.0f}%)")
    summary.append(f"Category B Success Rate: {category_b_success}/5 ({category_b_success/5*100:.0f}%)")
    summary.append(f"\nAverage Chunks Retrieved (Category A): {avg_chunks_a:.1f}")
    summary.append(f"Average Chunks Retrieved (Category B): {avg_chunks_b:.1f}")
    
    summary.append("\n" + "=" * 80)
    
    return "\n".join(summary)

if __name__ == '__main__':
    main()
