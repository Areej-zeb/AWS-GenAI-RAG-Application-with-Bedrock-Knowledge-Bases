"""
Quick test for out-of-scope questions
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.chatbot import BedrockRAGChatbot, print_response

# Configuration
KNOWLEDGE_BASE_ID = 'U2CPFCOLJU'
MODEL_ID = 'amazon.nova-pro-v1:0'
REGION = 'us-east-1'

print("> Testing out-of-scope responses...\n")

# Initialize chatbot
chatbot = BedrockRAGChatbot(
    knowledge_base_id=KNOWLEDGE_BASE_ID,
    model_id=MODEL_ID,
    region=REGION
)

# Test out-of-scope questions
out_of_scope_questions = [
    "What is the weather today?",
    "How do I make chocolate chip cookies?",
    "What is the stock price of Amazon?"
]

for question in out_of_scope_questions:
    print(f"\n{'='*80}")
    print(f"Q: {question}")
    print('='*80)
    
    response = chatbot.chat(question)
    print(f"\nA: {response['answer']}\n")

print("\n[SUCCESS] Test complete!")
