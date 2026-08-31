"""
Test bold text formatting (** removal)
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.chatbot import print_response, Colors

# Mock response with bold text
mock_response = {
    'success': True,
    'answer': """The main security threats include:

1. **Context Window Overflow**:
- **Threat**: LLMs process limited information
- **Mitigation**: Implement input management

2. **Agent Vulnerabilities**:
- **Best Practice**: Secure agent interactions

Additionally, AWS recommends **real-time monitoring** and **threat detection**.""",
    'citations': [
        {'source': 's3://bucket/navigating-security-landscape-genai.pdf', 'type': 'S3'}
    ],
    'retrieved_chunks': [
        {
            'content': 'Sample chunk content about security',
            'score': 0.95
        }
    ],
    'num_chunks': 1
}

print(f"{Colors.BOLD}Testing Bold Text Formatting{Colors.ENDC}\n")
print("Expected: ** should be removed and text highlighted in yellow\n")
print("="*80)

print_response(mock_response)

print(f"\n{Colors.GREEN}✓ If bold text appears in YELLOW without **, the fix worked!{Colors.ENDC}")
print(f"{Colors.RED}✗ If you still see **, the fix needs adjustment{Colors.ENDC}\n")
