"""
Debug script to test Bedrock API directly
"""

import boto3
import json

KB_ID = 'U2CPFCOLJU'
REGION = 'us-east-1'

print("Testing Bedrock Agent Runtime API...\n")

# Initialize client
client = boto3.client('bedrock-agent-runtime', region_name=REGION)

# Test 1: Try retrieve_and_generate (simplest form)
print("=" * 80)
print("TEST 1: retrieve_and_generate (minimal config)")
print("=" * 80)

try:
    response = client.retrieve_and_generate(
        input={'text': 'What is Amazon Bedrock?'},
        retrieveAndGenerateConfiguration={
            'type': 'KNOWLEDGE_BASE',
            'knowledgeBaseConfiguration': {
                'knowledgeBaseId': KB_ID,
                'modelArn': 'arn:aws:bedrock:us-east-1::foundation-model/anthropic.claude-3-sonnet-20240229-v1:0'
            }
        }
    )
    print("✅ SUCCESS!")
    print(f"\nAnswer: {response['output']['text'][:200]}...")
    
except Exception as e:
    print(f"❌ FAILED: {e}\n")

# Test 2: Try retrieve only
print("\n" + "=" * 80)
print("TEST 2: retrieve (get chunks only, no generation)")
print("=" * 80)

try:
    response = client.retrieve(
        knowledgeBaseId=KB_ID,
        retrievalQuery={'text': 'What is Amazon Bedrock?'}
    )
    print("✅ SUCCESS!")
    print(f"\nRetrieved {len(response['retrievalResults'])} chunks")
    if response['retrievalResults']:
        first_chunk = response['retrievalResults'][0]
        print(f"First chunk content: {first_chunk['content']['text'][:150]}...")
        print(f"Score: {first_chunk.get('score', 'N/A')}")
    
except Exception as e:
    print(f"❌ FAILED: {e}\n")

print("\n" + "=" * 80)
print("Testing complete")
print("=" * 80)
