"""
Quick test of the RAG chatbot - single question
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.chatbot import BedrockRAGChatbot, print_response

# Configuration
KNOWLEDGE_BASE_ID = 'U2CPFCOLJU'
MODEL_ID = 'amazon.nova-pro-v1:0'
REGION = 'us-east-1'

print("> Initializing Bedrock RAG Chatbot...")
print(f"   Knowledge Base ID: {KNOWLEDGE_BASE_ID}")
print(f"   Model: {MODEL_ID}")
print(f"   Region: {REGION}\n")

# Initialize chatbot
chatbot = BedrockRAGChatbot(
    knowledge_base_id=KNOWLEDGE_BASE_ID,
    model_id=MODEL_ID,
    region=REGION
)

print("[SUCCESS] Chatbot initialized!\n")

# Test question
test_question = "What is Amazon Bedrock?"

print(f"> Testing with question: {test_question}\n")

# Get response
response = chatbot.chat(test_question)

# Print formatted response
print_response(response)

print("\n[SUCCESS] Test complete!")
print("\nIf this worked, you can now run:")
print("  python chatbot.py          (for interactive mode)")
print("  python run_tests.py        (for all 10 test questions)")
