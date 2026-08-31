# 🏗️ RAG Application Architecture

## System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         RAG APPLICATION FLOW                             │
└─────────────────────────────────────────────────────────────────────────┘

┌──────────────┐
│   You Ask    │  "What are the differences between Claude and Titan
│  Question    │   models in Amazon Bedrock?"
└──────┬───────┘
       │
       ↓
┌──────────────────────────────────────────────────────────────────────────┐
│  PHASE 3: Python Chatbot (chatbot.py)                                    │
│  ┌────────────────────────────────────────────────────────────────┐     │
│  │  boto3.bedrock_agent_runtime.retrieve_and_generate()           │     │
│  │  • Takes user question                                          │     │
│  │  • Calls Bedrock Knowledge Base API                            │     │
│  │  • Returns answer with citations                               │     │
│  └────────────────────────────────────────────────────────────────┘     │
└──────────────────────┬───────────────────────────────────────────────────┘
                       │
                       ↓
┌──────────────────────────────────────────────────────────────────────────┐
│  PHASE 2: Bedrock Knowledge Base                                         │
│  ┌────────────────────────────────────────────────────────────────┐     │
│  │  Knowledge Base (genai-docs-kb)                                │     │
│  │  • Orchestrates RAG pipeline                                   │     │
│  │  • Manages retrieval + generation                              │     │
│  └────────────────────────────────────────────────────────────────┘     │
│                               │                                           │
│                               ↓                                           │
│  ┌─────────────────────────────────────────────────────────────┐        │
│  │  STEP 1: Retrieval (Finding Relevant Chunks)                │        │
│  │  ┌───────────────────────────────────────────────────────┐  │        │
│  │  │  1. Convert question to embedding vector             │  │        │
│  │  │     Model: Titan Embeddings G1 - Text                │  │        │
│  │  │     Output: 1536-dimensional vector                   │  │        │
│  │  └───────────────────────────────────────────────────────┘  │        │
│  │                          ↓                                   │        │
│  │  ┌───────────────────────────────────────────────────────┐  │        │
│  │  │  2. Search vector database for similar chunks        │  │        │
│  │  │     Store: OpenSearch Serverless                      │  │        │
│  │  │     Returns: Top 5 most relevant document chunks      │  │        │
│  │  └───────────────────────────────────────────────────────┘  │        │
│  └─────────────────────────────────────────────────────────────┘        │
│                               │                                           │
│                               ↓                                           │
│  ┌─────────────────────────────────────────────────────────────┐        │
│  │  STEP 2: Generation (Creating Answer)                       │        │
│  │  ┌───────────────────────────────────────────────────────┐  │        │
│  │  │  3. Combine question + retrieved chunks + prompt     │  │        │
│  │  │     Model: Claude 3 Sonnet (or Titan Text)           │  │        │
│  │  │     Input: Context-enriched prompt                    │  │        │
│  │  │     Output: Natural language answer                   │  │        │
│  │  └───────────────────────────────────────────────────────┘  │        │
│  └─────────────────────────────────────────────────────────────┘        │
└──────────────────────┬───────────────────────────────────────────────────┘
                       │
                       ↓
┌──────────────────────────────────────────────────────────────────────────┐
│  Data Storage Layer (Created in PHASE 1)                                 │
│  ┌────────────────────────────────────────────────────────────────┐     │
│  │  S3 Bucket: bedrock-rag-genai-kb-xxx                          │     │
│  │  └─ documents/                                                 │     │
│  │     ├─ AmazonBedrock_UserGuide.pdf                            │     │
│  │     ├─ aws-caf-for-ai.pdf                                     │     │
│  │     └─ ... (8 more PDFs)                                      │     │
│  └────────────────────────────────────────────────────────────────┘     │
│                               │                                           │
│                               ↓ (Synced & Chunked in Phase 2)            │
│  ┌────────────────────────────────────────────────────────────────┐     │
│  │  OpenSearch Serverless Collection                             │     │
│  │  ├─ Document chunks (~500-800 total)                          │     │
│  │  ├─ Embeddings (1536-dim vectors)                             │     │
│  │  ├─ Metadata (source, page, etc.)                             │     │
│  │  └─ Vector index for similarity search                        │     │
│  └────────────────────────────────────────────────────────────────┘     │
└──────────────────────────────────────────────────────────────────────────┘
```

---

## Phase-by-Phase Breakdown

### 🔵 PHASE 1: Foundation (Current)

**What You're Creating:**
- S3 bucket to store documents
- IAM role for permissions
- Enable Bedrock model access

**Key Components:**
```
S3 Bucket (bedrock-rag-genai-kb-xxx)
└─ documents/
   └─ 10 PDF files

IAM Role (BedrockKnowledgeBaseRole)
├─ Trust: Bedrock service can assume role
└─ Permissions:
   ├─ Read from S3
   ├─ Write to OpenSearch Serverless
   └─ Invoke Bedrock models

Bedrock Model Access
├─ Titan Embeddings G1 - Text (for vectors)
└─ Claude 3 Sonnet (for answers)
```

---

### 🟢 PHASE 2: Knowledge Base Setup

**What You'll Create:**
- Bedrock Knowledge Base
- Data source pointing to S3
- OpenSearch Serverless collection (auto-created)
- Sync job to process documents

**Processing Pipeline:**
```
Document Processing (Automated by Bedrock):

1. INGESTION
   S3 PDF → Text Extraction → Clean Text

2. CHUNKING
   Clean Text → Split into chunks (300 tokens each with 20% overlap)
   
   Example:
   "Amazon Bedrock is a fully managed service..." (Chunk 1, tokens 1-300)
   "...managed service that offers a choice..." (Chunk 2, tokens 241-540)
   "...choice of foundation models..." (Chunk 3, tokens 481-780)

3. EMBEDDING
   Each chunk → Titan Embeddings → 1536-dimensional vector
   
   Example:
   "Amazon Bedrock is..." → [0.234, -0.123, 0.456, ..., 0.789]

4. INDEXING
   Store in OpenSearch Serverless:
   {
     "text": "Amazon Bedrock is a fully managed service...",
     "vector": [0.234, -0.123, ...],
     "metadata": {
       "source": "AmazonBedrock_UserGuide.pdf",
       "page": 5,
       "chunk_id": "abc123"
     }
   }
```

---

### 🟡 PHASE 3: Python Chatbot

**What You'll Build:**
- Python script using boto3
- Interactive chat interface
- API calls to Bedrock Knowledge Base

**Code Flow:**
```python
# Simplified chatbot.py structure

import boto3

# Initialize client
client = boto3.client('bedrock-agent-runtime', region='us-east-1')

# User asks question
question = "What are the differences between Claude and Titan?"

# Call RetrieveAndGenerate API
response = client.retrieve_and_generate(
    input={'text': question},
    retrieveAndGenerateConfiguration={
        'type': 'KNOWLEDGE_BASE',
        'knowledgeBaseConfiguration': {
            'knowledgeBaseId': 'YOUR_KB_ID',
            'modelArn': 'arn:aws:bedrock:us-east-1::foundation-model/anthropic.claude-3-sonnet-...'
        }
    }
)

# Extract answer and citations
answer = response['output']['text']
citations = response['citations']

# Display to user
print(f"Answer: {answer}")
print(f"Sources: {citations}")
```

---

### 🔴 PHASE 4: Testing & Analysis

**What You'll Do:**
- Run 10 test questions
- Analyze retrieval accuracy
- Compare RAG vs. direct LLM responses
- Document findings

**Testing Matrix:**
```
┌─────────────┬───────────────┬─────────────┬──────────────────┐
│  Question   │  Expected     │  Chunks     │  RAG vs Direct   │
│  Type       │  Answer?      │  Retrieved  │  LLM             │
├─────────────┼───────────────┼─────────────┼──────────────────┤
│  Q1-Q5      │  Yes (in      │  Should be  │  RAG: Grounded   │
│  Answerable │  documents)   │  relevant   │  Direct: May     │
│             │               │             │  hallucinate     │
├─────────────┼───────────────┼─────────────┼──────────────────┤
│  Q6-Q10     │  No (not in   │  May be     │  RAG: Should say │
│  Unknown    │  documents)   │  irrelevant │  "I don't know"  │
│             │               │             │  Direct: May     │
│             │               │             │  make up answer  │
└─────────────┴───────────────┴─────────────┴──────────────────┘
```

---

## RAG vs. Direct LLM Call

### Direct LLM Call (No RAG)
```
User Question → LLM → Answer (may hallucinate)

Problems:
❌ May make up information
❌ No source citations
❌ Knowledge cutoff limitations
❌ Can't access your specific documents
```

### RAG with Knowledge Base
```
User Question → Retrieve Relevant Docs → LLM + Context → Answer with Citations

Benefits:
✅ Grounded in your documents
✅ Provides source citations
✅ Up-to-date with your data
✅ Can say "I don't know" when appropriate
✅ Reduces hallucinations
```

---

## Data Flow Example

### Example Question: "What security measures does Bedrock have?"

#### Step 1: Embedding
```
Question text → Titan Embeddings
"What security measures does Bedrock have?"
→ [0.12, -0.34, 0.56, ..., 0.89]  (1536 numbers)
```

#### Step 2: Vector Search
```
Query vector → OpenSearch Serverless
Find top 5 most similar chunks:

Match 1 (score: 0.92)
  Source: navigating-security-landscape-genai.pdf
  Text: "Amazon Bedrock provides encryption at rest and in transit..."

Match 2 (score: 0.88)
  Source: AmazonBedrock_UserGuide.pdf
  Text: "Data protection in Bedrock includes VPC isolation..."

Match 3 (score: 0.85)
  Source: generative-ai-lens.pdf
  Text: "Security best practices for GenAI include IAM policies..."

[... 2 more matches]
```

#### Step 3: Generate Answer
```
Prompt to Claude:
"Based on the following context, answer the question.
If the answer is not in the context, say you don't know.

Context:
[Chunk 1 text]
[Chunk 2 text]
[Chunk 3 text]

Question: What security measures does Bedrock have?

Answer:"

Claude Response:
"Amazon Bedrock implements several security measures including:
1. Encryption at rest and in transit
2. VPC isolation for network security
3. IAM policies for access control
[...more details...]

Sources: navigating-security-landscape-genai.pdf (page 12), 
         AmazonBedrock_UserGuide.pdf (page 45)"
```

---

## Technology Stack

```
┌────────────────────────────────────────────────────────┐
│  Application Layer                                     │
│  • Python 3.9+                                        │
│  • boto3 (AWS SDK)                                    │
│  • python-dotenv (config)                             │
└────────────────────────────────────────────────────────┘
                       ↕
┌────────────────────────────────────────────────────────┐
│  AWS Services Layer                                    │
│  • Bedrock Knowledge Bases (RAG orchestration)        │
│  • Bedrock Runtime (model inference)                  │
│  • S3 (document storage)                              │
│  • OpenSearch Serverless (vector database)            │
│  • IAM (access control)                               │
└────────────────────────────────────────────────────────┘
                       ↕
┌────────────────────────────────────────────────────────┐
│  Foundation Models                                     │
│  • Titan Embeddings G1 (1536-dim vectors)            │
│  • Claude 3 Sonnet (text generation)                  │
│  • [Alternative: Titan Text G1 Express]               │
└────────────────────────────────────────────────────────┘
```

---

## Key Concepts

### 1. Embeddings
- Convert text to numbers (vectors)
- Similar meanings → similar vectors
- Enables semantic search

### 2. Vector Database
- Stores embeddings
- Finds similar vectors quickly
- Returns most relevant chunks

### 3. Chunking
- Splits documents into pieces
- Keeps related content together
- Balances context vs. precision

### 4. Retrieval Augmented Generation (RAG)
- Combines retrieval + generation
- Grounds LLM responses in data
- Reduces hallucinations

---

## Next Steps

**👉 Ready to start?**
1. Open `QUICK-START.md` for overview
2. Open `PHASE1-CHECKLIST.md` to begin
3. Create your first AWS resources!

Good luck! 🚀
