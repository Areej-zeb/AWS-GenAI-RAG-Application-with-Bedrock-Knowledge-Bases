# AWS Bedrock RAG Chatbot

**Author**: Areej  
**Date**: August 2026  
**Project**: Week 8 - Cloudelligent AWS GenAI Training

A production-ready Retrieval-Augmented Generation (RAG) chatbot built with Amazon Bedrock Knowledge Bases, demonstrating enterprise-grade document grounding and hallucination prevention.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Usage](#usage)
- [Test Results](#test-results)
- [Documentation](#documentation)
- [Configuration](#configuration)
- [License](#license)

---

## 🎯 Overview

This RAG chatbot uses Amazon Bedrock Knowledge Bases to answer questions grounded in 10 AWS Generative AI whitepapers. It achieves:

- **100% accuracy** on in-scope questions
- **0% hallucination rate** on out-of-scope questions
- **96.8% average relevance** in document retrieval
- **3.3 seconds** average response time

### What is RAG?

Retrieval-Augmented Generation combines:
1. **Retrieval**: Finding relevant documents from a knowledge base
2. **Augmentation**: Adding retrieved context to the user's query
3. **Generation**: Using an LLM to generate grounded answers

This prevents hallucination and ensures answers are based on authoritative sources.

---

## ✨ Features

### Core Capabilities
- ✅ **Document-Grounded Answers**: All responses backed by source documents
- ✅ **Citation Tracking**: Full traceability to source PDFs
- ✅ **Hallucination Prevention**: Declines out-of-scope questions
- ✅ **Multi-Document Synthesis**: Combines information from multiple sources
- ✅ **Interactive CLI**: Professional terminal interface with colors

### Technical Features
- ✅ **Vector Search**: Semantic similarity matching using embeddings
- ✅ **Chunking Strategy**: 300 tokens with 20% overlap
- ✅ **Multiple Interfaces**: Interactive mode, batch testing, API-ready
- ✅ **Comprehensive Logging**: Query history and result export
- ✅ **Error Handling**: Robust error management and user feedback

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Query                              │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              Bedrock Knowledge Base (Retrieve API)              │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  1. Generate Query Embedding (Titan Embeddings V2)       │   │
│  │  2. Vector Search in OpenSearch Serverless               │   │
│  │  3. Return Top 5 Most Relevant Chunks                    │   │
│  └──────────────────────────────────────────────────────────┘   │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Context Assembly                             │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  System Prompt + Retrieved Chunks + User Query           │   │
│  └──────────────────────────────────────────────────────────┘   │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│           Amazon Nova Pro (Generation Model)                    │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Generates answer based ONLY on provided context         │   │
│  │  If no relevant info → declines to answer                │   │
│  └──────────────────────────────────────────────────────────┘   │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              Response: Answer + Citations + Chunks              │
└─────────────────────────────────────────────────────────────────┘
```

### AWS Services Used

| Service | Purpose |
|---------|---------|
| **Amazon Bedrock** | Foundation model access (Nova Pro) |
| **Bedrock Knowledge Bases** | RAG orchestration |
| **Titan Embeddings V2** | Document and query vectorization |
| **OpenSearch Serverless** | Vector database |
| **Amazon S3** | Document storage |
| **IAM** | Access control |

---

## 📁 Project Structure

```
week8/
├── src/
│   └── chatbot.py              # Main chatbot implementation
│
├── scripts/
│   ├── run_tests.py            # Batch test runner (10 questions)
│   └── test_questions.txt      # Test question list
│
├── tests/
│   ├── quick_test.py           # Single question test
│   ├── test_api.py             # API integration test
│   └── test_out_of_scope.py    # Out-of-scope handling test
│
├── documentation/
│   ├── TASK2-RESULTS.md        # Complete analysis and results ⭐
│   ├── PHASE3-CHECKLIST.md     # Implementation checklist
│   └── ARCHITECTURE.md         # System architecture details
│
├── results/
│   ├── test_results.json       # Full test results (JSON)
│   └── test_summary.txt        # Test summary report
│
├── docs/
│   └── *.pdf                   # 10 AWS GenAI whitepapers (knowledge base)
│
├── screenshots/
│   └── *.png                   # Demo screenshots
│
├── README.md                   # This file
└── requirements.txt            # Python dependencies
```

---

## 📦 Prerequisites

### AWS Requirements
- AWS Account with Bedrock access
- AWS CLI configured with credentials
- IAM permissions for:
  - `bedrock:*`
  - `bedrock-agent:*`
  - `bedrock-runtime:*`
  - `s3:GetObject`

### System Requirements
- Python 3.8 or higher
- boto3 library
- Internet connection (for AWS API calls)

### Knowledge Base
- Knowledge Base ID: `U2CPFCOLJU` (or update in config)
- 10 AWS GenAI whitepapers synced
- Embeddings model: Titan Text Embeddings V2

---

## 🚀 Installation

### 1. Clone the Repository

```bash
cd C:\Users\LENOVO\Documents\Cloudelligent\week8
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

**requirements.txt**:
```
boto3>=1.28.0
botocore>=1.31.0
```

### 3. Configure AWS Credentials

```bash
aws configure
```

Provide:
- AWS Access Key ID
- AWS Secret Access Key
- Default region: `us-east-1`

### 4. Verify Bedrock Access

```bash
aws bedrock list-foundation-models --region us-east-1 --query "modelSummaries[?contains(modelId, 'nova')]"
```

### 5. Update Configuration

Edit `src/chatbot.py`:

```python
KNOWLEDGE_BASE_ID = 'U2CPFCOLJU'  # Your KB ID
MODEL_ID = 'amazon.nova-pro-v1:0'
REGION = 'us-east-1'
```

---

## 💻 Usage

### Interactive Mode

Run the chatbot in conversational mode:

```bash
python src\chatbot.py
```

**Features**:
- Type questions and get instant answers
- View conversation history
- Export results to JSON
- See session statistics

**Commands**:
- `help` - Show example questions
- `history` - View recent conversations
- `stats` - Session statistics
- `export` - Save conversation to JSON
- `quit` - Exit

**Example Session**:
```
You ▶ What is Amazon Bedrock?

[SUCCESS] Retrieved 5 relevant chunks

════════════════════════════════════════════════════════════════
ANSWER
════════════════════════════════════════════════════════════════
  Amazon Bedrock is a fully managed service that makes base
  models from Amazon and third-party model providers accessible
  through an API...

════════════════════════════════════════════════════════════════
SOURCES (2 documents)
════════════════════════════════════════════════════════════════
  1. AmazonBedrock_UserGuide.pdf
  2. SummerSchool2024-aws-bedrock.pdf
```

---

### Quick Test (Single Question)

Test with one question:

```bash
python tests\quick_test.py
```

Output:
- Single question test
- Full response with chunks and citations
- Quick validation (~5 seconds)

---

### Batch Testing (10 Questions)

Run the full test suite:

```bash
python scripts\run_tests.py
```

**Tests**:
- 5 answerable questions (from knowledge base)
- 5 out-of-scope questions (should decline)
- Results saved to `results/test_results.json`

**Duration**: ~30-40 seconds

---

### Out-of-Scope Testing

Test hallucination prevention:

```bash
python tests\test_out_of_scope.py
```

Verifies the chatbot properly declines questions outside the knowledge base.

---

## 📊 Test Results

### Performance Metrics

| Metric | Value |
|--------|-------|
| **Total Questions Tested** | 10 |
| **In-Scope Success Rate** | 100% (5/5) |
| **Out-of-Scope Success Rate** | 100% (5/5) |
| **Average Relevance Score** | 96.8% |
| **Average Response Time** | 3.3 seconds |
| **Hallucination Rate** | 0% |

### Example Results

#### ✅ Answerable Question

**Q**: "What is RAG and how does it work with Bedrock?"

**Answer**: Detailed 1,086-character response explaining:
- RAG workflow (embedding → retrieval → augmentation → generation)
- Bedrock-specific implementation
- Vector database integration

**Chunks Retrieved**: 5 (98.14% relevance)  
**Sources**: 2 documents

---

#### ✅ Out-of-Scope Question

**Q**: "What is the weather forecast for tomorrow?"

**Answer**: "The question you asked is not in the scope of our knowledge base, so I cannot answer it."

**Chunks Retrieved**: 5 (low relevance)  
**Result**: Correctly declined ✓

---

### Detailed Analysis

See `documentation/TASK2-RESULTS.md` for:
- Retrieval accuracy analysis
- RAG vs Direct LLM comparison
- Chunking strategy justification
- Production recommendations

---

## 📚 Documentation

### Key Documents

1. **[TASK2-RESULTS.md](documentation/TASK2-RESULTS.md)** ⭐
   - Complete project analysis
   - Test results and metrics
   - RAG vs LLM comparison
   - Chunking strategy justification

2. **[ARCHITECTURE.md](documentation/ARCHITECTURE.md)**
   - System architecture
   - AWS service integration
   - Data flow diagrams

3. **[PHASE3-CHECKLIST.md](documentation/PHASE3-CHECKLIST.md)**
   - Implementation steps
   - Troubleshooting guide
   - Success criteria

---

## ⚙️ Configuration

### Chatbot Configuration

Located in `src/chatbot.py`:

```python
# Knowledge Base Configuration
KNOWLEDGE_BASE_ID = 'U2CPFCOLJU'
REGION = 'us-east-1'

# Model Configuration
MODEL_ID = 'amazon.nova-pro-v1:0'

# Retrieval Configuration (managed by KB)
CHUNK_SIZE = 300        # tokens
OVERLAP = 20%           # 60 tokens
NUM_RESULTS = 5         # chunks per query
```

### Alternative Models

You can switch generation models:

```python
# Claude 3 Sonnet
MODEL_ID = 'anthropic.claude-3-sonnet-20240229-v1:0'

# Claude 3.5 Sonnet
MODEL_ID = 'anthropic.claude-3-5-sonnet-20240620-v1:0'

# Amazon Titan
MODEL_ID = 'amazon.titan-text-express-v1'
```

**Note**: Update the prompt format in code if switching model families.

---

## 🔧 Troubleshooting

### Common Issues

#### 1. "AccessDeniedException"

**Cause**: Missing IAM permissions

**Solution**:
```bash
# Verify credentials
aws sts get-caller-identity

# Check Bedrock access
aws bedrock list-foundation-models --region us-east-1
```

Ensure IAM policy includes:
- `bedrock:InvokeModel`
- `bedrock-agent-runtime:Retrieve`
- `bedrock-runtime:InvokeModel`

---

#### 2. "ValidationException: Invalid Knowledge Base ID"

**Cause**: Incorrect KB ID

**Solution**:
```bash
# List your knowledge bases
aws bedrock-agent list-knowledge-bases --region us-east-1
```

Update `KNOWLEDGE_BASE_ID` in `src/chatbot.py`

---

#### 3. No chunks retrieved (0 results)

**Cause**: Knowledge base not synced

**Solution**:
1. Go to Bedrock Console → Knowledge Bases
2. Select your KB
3. Click "Sync" on the data source
4. Wait for sync to complete (~5-10 minutes)

---

#### 4. "ThrottlingException"

**Cause**: Too many requests

**Solution**:
- Add delays between requests
- Request quota increase in AWS Console
- Use exponential backoff

---

## 🎯 Use Cases

This RAG solution is ideal for:

- **Internal Knowledge Management**: Employee self-service documentation
- **Customer Support**: First-line chatbot with document grounding
- **Compliance Applications**: Auditable, traceable answers
- **Technical Documentation**: Developer support
- **Training Systems**: Interactive learning with authoritative content

---

## 📈 Future Enhancements

### Planned Improvements

1. **Web UI**: Build Streamlit or Flask web interface
2. **Monitoring**: Add CloudWatch metrics and dashboards
3. **Caching**: Implement Redis for common queries
4. **Multi-Lingual**: Add support for non-English queries
5. **Feedback Loop**: User rating system for answers
6. **PDF Preprocessing**: Clean metadata before ingestion
7. **Advanced Chunking**: Implement semantic chunking

---

## 📝 License

This project is for educational purposes as part of the Cloudelligent AWS GenAI Training Program.

---

## 🙏 Acknowledgments

- **AWS Bedrock Team**: For Knowledge Bases and Nova models
- **Cloudelligent**: For AWS GenAI training program
- **AWS Documentation**: For comprehensive whitepapers

---

## 📧 Contact

**Developer**: Areej  
**Project**: Week 8 - Cloudelligent AWS GenAI Training  
**Date**: August 2026

For questions or feedback, please refer to the project documentation.

---

## 🚀 Quick Start Summary

```bash
# 1. Install dependencies
pip install boto3

# 2. Configure AWS
aws configure

# 3. Update KB ID in src/chatbot.py

# 4. Run chatbot
python src\chatbot.py

# 5. Or run tests
python scripts\run_tests.py
```

**That's it!** You're ready to use the RAG chatbot.

---

**Project Status**: ✅ Production Ready  
**Last Updated**: August 30, 2026
