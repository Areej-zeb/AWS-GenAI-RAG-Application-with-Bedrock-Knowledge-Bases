"""
Test answer formatting with long response
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.chatbot import BedrockRAGChatbot, print_response

# Configuration
KNOWLEDGE_BASE_ID = 'U2CPFCOLJU'
MODEL_ID = 'amazon.nova-pro-v1:0'
REGION = 'us-east-1'

print("> Testing answer formatting with long response...\n")

# Initialize chatbot
chatbot = BedrockRAGChatbot(
    knowledge_base_id=KNOWLEDGE_BASE_ID,
    model_id=MODEL_ID,
    region=REGION
)

# Test with a question that gives a long answer
question = "What are the main security threat vectors identified for generative AI applications, and what mitigation strategies does AWS recommend?"

print(f"Q: {question}\n")

response = chatbot.chat(question)
print_response(response)

print("\n[SUCCESS] Formatting test complete!")
