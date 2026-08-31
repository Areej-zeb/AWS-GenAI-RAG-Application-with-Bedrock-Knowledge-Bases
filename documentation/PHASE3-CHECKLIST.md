# ✅ PHASE 3 CHECKLIST - Build Python RAG Chatbot

## 🎯 Goal
Build a Python chatbot using Bedrock's RetrieveAndGenerate API to answer questions grounded in your Knowledge Base documents.

**Time Required**: 60-80 minutes

---

## 📋 Prerequisites (From Phase 2)

Before starting, ensure you have:
- [x] Knowledge Base created: `genai-docs-kb-areej`
- [x] Knowledge Base synced successfully (10 documents)
- [ ] Knowledge Base ID obtained
- [ ] Python 3.8+ installed
- [ ] AWS CLI configured with credentials
- [ ] boto3 library installed

---

## 🚀 STEP-BY-STEP GUIDE

### ☐ STEP 1: Get Your Knowledge Base ID

#### 1.1: Using AWS CLI
```bash
aws bedrock-agent list-knowledge-bases --region us-east-1 --query "knowledgeBaseSummaries[?name=='genai-docs-kb-areej'].knowledgeBaseId" --output text
```

**Write it here**: `_________________________________`

#### 1.2: Alternative - AWS Console
- [ ] Go to Bedrock Console → Knowledge Bases
- [ ] Click on `genai-docs-kb-areej`
- [ ] Copy the **Knowledge base ID** from the details page
- [ ] It looks like: `ABC123XYZ` or similar

---

### ☐ STEP 2: Setup Python Environment

#### 2.1: Check Python Version
```bash
python --version
```
- [ ] Python 3.8 or higher installed

#### 2.2: Install Required Libraries
```bash
pip install boto3
```

**Optional** (for better formatting):
```bash
pip install colorama
```

#### 2.3: Verify boto3 Installation
```bash
python -c "import boto3; print(boto3.__version__)"
```
- [ ] boto3 installed successfully

---

### ☐ STEP 3: Configure the Chatbot Script

#### 3.1: Open chatbot.py
- [ ] File location: `C:\Users\LENOVO\Documents\Cloudelligent\week8\chatbot.py`
- [ ] Open in your preferred editor

#### 3.2: Update Configuration
Find this section near the bottom of the file:

```python
KNOWLEDGE_BASE_ID = 'YOUR_KB_ID_HERE'  # TODO: Replace with your actual KB ID
MODEL_ID = 'anthropic.claude-3-sonnet-20240229-v1:0'
REGION = 'us-east-1'
```

**Replace** `'YOUR_KB_ID_HERE'` with your actual Knowledge Base ID from Step 1.

Example:
```python
KNOWLEDGE_BASE_ID = 'ABC123XYZ'  # Your actual KB ID
```

- [ ] Knowledge Base ID updated in script
- [ ] Region is correct (`us-east-1` or your region)
- [ ] Model ID is correct (Claude 3 Sonnet)

#### 3.3: Save the File
- [ ] Save `chatbot.py`

---

### ☐ STEP 4: Test the Chatbot - First Run

#### 4.1: Run the Script
```bash
cd C:\Users\LENOVO\Documents\Cloudelligent\week8
python chatbot.py
```

#### 4.2: Expected Output
You should see:
```
🚀 Initializing Bedrock RAG Chatbot...
   Knowledge Base ID: ABC123XYZ
   Model: anthropic.claude-3-sonnet-20240229-v1:0
   Region: us-east-1
✅ Chatbot initialized successfully!

================================================================================
🤖 AWS Bedrock RAG Chatbot - Interactive Mode
================================================================================

Commands:
  - Type your question and press Enter
  - Type 'quit' or 'exit' to stop
  - Type 'history' to see conversation history
  - Type 'export' to save results to JSON

================================================================================

💬 You: 
```

- [ ] Chatbot starts without errors
- [ ] Interactive prompt appears

---

### ☐ STEP 5: Test with Simple Questions

#### 5.1: Test Question 1
**Type**: `What is Amazon Bedrock?`

**Expected**:
- [ ] Answer appears with detailed information
- [ ] Shows number of chunks retrieved (e.g., "Retrieved 3 relevant chunks")
- [ ] Shows source citations (S3 document locations)
- [ ] Answer is grounded in your documents

#### 5.2: Test Question 2
**Type**: `What is RAG?`

**Expected**:
- [ ] Detailed explanation of Retrieval-Augmented Generation
- [ ] Multiple chunks retrieved
- [ ] Citations to source documents

#### 5.3: Test Question 3 (Should NOT Know)
**Type**: `What is the weather today?`

**Expected**:
- [ ] Chatbot says it doesn't have this information
- [ ] OR says information not found in documents
- [ ] Does NOT make up weather information

---

### ☐ STEP 6: Run the 10 Test Questions

#### 6.1: Create Test Script
Create a new file `run_tests.py`:

```python
from chatbot import BedrockRAGChatbot, run_test_questions
import json

# Configuration
KNOWLEDGE_BASE_ID = 'YOUR_KB_ID_HERE'  # Same as chatbot.py
MODEL_ID = 'anthropic.claude-3-sonnet-20240229-v1:0'
REGION = 'us-east-1'

# Test questions
test_questions = [
    # Category A: Answerable from documents
    "What is Amazon Bedrock and what are its key features?",
    "What is Retrieval-Augmented Generation (RAG) and how does it work with Bedrock?",
    "What are the security best practices for implementing generative AI on AWS?",
    "Explain the AWS Cloud Adoption Framework for AI. What are the key pillars?",
    "What is Amazon SageMaker Studio and what are the admin best practices?",
    
    # Category B: NOT in documents
    "What is the current stock price of Amazon (AMZN)?",
    "How do I make chocolate chip cookies from scratch?",
    "What is the weather forecast for New York City tomorrow?",
    "Who won the FIFA World Cup in 2024?",
    "What is the recipe for Coca-Cola's secret formula?"
]

# Initialize chatbot
print("🚀 Initializing chatbot for testing...")
chatbot = BedrockRAGChatbot(
    knowledge_base_id=KNOWLEDGE_BASE_ID,
    model_id=MODEL_ID,
    region=REGION
)

# Run tests
results = run_test_questions(chatbot, test_questions)

# Export results
with open('test_results.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print("\n✅ Testing complete! Results saved to test_results.json")
```

- [ ] Create `run_tests.py` file
- [ ] Update `KNOWLEDGE_BASE_ID` with your KB ID
- [ ] Save the file

#### 6.2: Run the Tests
```bash
python run_tests.py
```

**This will**:
- Run all 10 test questions automatically
- Show responses for each question
- Display retrieved chunks and citations
- Save results to `test_results.json`

**Time**: ~10-15 minutes (depends on model response time)

- [ ] All 10 tests completed
- [ ] Results saved to `test_results.json`

---

### ☐ STEP 7: Analyze the Results

#### 7.1: Review Category A Questions (Answerable)
For questions 1-5, verify:
- [ ] Detailed, accurate answers provided
- [ ] 3-5 chunks retrieved per question
- [ ] Citations include S3 document URIs
- [ ] Information matches your documents
- [ ] No hallucination or made-up facts

#### 7.2: Review Category B Questions (NOT Answerable)
For questions 6-10, verify:
- [ ] Chatbot indicates information not available
- [ ] Does NOT make up answers
- [ ] Says something like "I cannot find this in the documents"
- [ ] Retrieved 0 chunks OR low-relevance chunks

#### 7.3: Evaluate Retrieval Accuracy
Check `test_results.json`:
- [ ] Open the file and review chunk content
- [ ] Verify chunks are relevant to questions
- [ ] Check relevance scores (if available)
- [ ] Note any cases where wrong chunks were retrieved

---

## 📊 Document Your Findings

### ☐ Task 2 Requirements Documentation

Create `TASK2-RESULTS.md` with these sections:

#### (a) Retrieval Accuracy
- [ ] Did the right chunks come back?
- [ ] Were they relevant to the questions?
- [ ] Any cases of poor retrieval?
- [ ] Relevance scores analysis

#### (b) RAG vs Direct LLM Comparison
- [ ] Cases where RAG outperformed direct LLM
- [ ] Examples of grounding preventing hallucination
- [ ] Category B questions: RAG correctly said "I don't know"

#### (c) Chunking Strategy Justification
- [ ] Why 300 tokens?
- [ ] Why 20% overlap?
- [ ] Did it work well?
- [ ] Any improvements needed?

---

## ✅ Phase 3 Completion Checklist

Before marking Phase 3 complete, verify:

- [ ] Python chatbot working (`chatbot.py`)
- [ ] Knowledge Base ID configured correctly
- [ ] Interactive mode tested successfully
- [ ] Test script created (`run_tests.py`)
- [ ] All 10 test questions run
- [ ] Results exported to `test_results.json`
- [ ] Category A questions answered correctly (grounded)
- [ ] Category B questions properly rejected ("I don't know")
- [ ] Results documented in `TASK2-RESULTS.md`
- [ ] Retrieval accuracy analyzed
- [ ] RAG vs LLM comparison documented
- [ ] Chunking strategy justified

**Phase 3 Completed On**: _____________________
**Time Taken**: __________ minutes

---

## ⚠️ Troubleshooting

### Issue: "AccessDeniedException" when running chatbot
**Solution**: 
- Check AWS CLI credentials: `aws sts get-caller-identity`
- Verify IAM permissions for Bedrock Agent Runtime
- Ensure region is correct in script

### Issue: "ValidationException: Invalid model ARN"
**Solution**: 
- Check if Claude 3 Sonnet is available in your region
- Try alternative model: `amazon.titan-text-express-v1`
- Verify model ID format is correct

### Issue: No chunks retrieved (0 chunks)
**Solution**: 
- Verify Knowledge Base sync completed
- Check Knowledge Base ID is correct
- Try simpler questions first
- Ensure documents have text content (not scanned images)

### Issue: "ThrottlingException"
**Solution**: 
- Wait a few seconds between requests
- Reduce number of concurrent calls
- Consider requesting quota increase

### Issue: Chatbot returns vague answers
**Solution**: 
- Questions may be too broad
- Try more specific questions
- Verify documents contain relevant information
- Check if chunks are too small (but 300 tokens should be fine)

---

## 🎯 Success Criteria

Phase 3 is successful when:

✅ Chatbot runs without errors  
✅ Category A questions get detailed, grounded answers  
✅ Category B questions get "I don't know" responses  
✅ Chunks retrieved are relevant (good retrieval accuracy)  
✅ Citations point to correct source documents  
✅ No hallucination for Category B questions  
✅ Results documented with examples and analysis  

---

## 🚀 Next Steps - Phase 4 (Final Documentation)

Once Phase 3 is complete, you'll need to:

1. **Create comprehensive documentation** (`TASK2-FINAL-REPORT.md`)
2. **Include screenshots** of chatbot in action
3. **Analyze retrieval accuracy** with specific examples
4. **Compare RAG vs LLM** with evidence
5. **Justify chunking strategy** with results

**Estimated Time**: 30-40 minutes

---

## 💡 Tips for Success

1. **Test incrementally** - Start with simple questions before running all 10
2. **Read the JSON results** - Lots of useful info in `test_results.json`
3. **Check chunk content** - Verify retrieved chunks actually answer the question
4. **Note edge cases** - Document any surprising or interesting results
5. **Compare answers** - Try same questions without RAG (direct LLM) to see the difference

---

**Phase 3 Status**: ☐ Not Started | ☐ In Progress | ☐ Complete

**Ready to start?** Let's get your Knowledge Base ID first!
