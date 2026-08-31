

import boto3
import json
from datetime import datetime
from botocore.exceptions import ClientError
import sys

# ANSI color codes for better terminal display
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    
    @staticmethod
    def disable():
        """Disable colors for systems that don't support ANSI"""
        Colors.HEADER = ''
        Colors.BLUE = ''
        Colors.CYAN = ''
        Colors.GREEN = ''
        Colors.YELLOW = ''
        Colors.RED = ''
        Colors.ENDC = ''
        Colors.BOLD = ''
        Colors.UNDERLINE = ''

# Check if terminal supports colors (basic check)
if sys.platform.startswith('win'):
    try:
        import os
        os.system('color')
    except:
        Colors.disable()


def print_banner():
    """Print welcome banner."""
    banner = f"""
{Colors.CYAN}{'═' * 80}
{Colors.BOLD}                    AWS BEDROCK RAG CHATBOT                    
{Colors.ENDC}{Colors.CYAN}{'═' * 80}{Colors.ENDC}

{Colors.YELLOW}> Powered by:{Colors.ENDC} Amazon Bedrock Knowledge Bases
{Colors.YELLOW}> Documents:{Colors.ENDC} 10 AWS GenAI Whitepapers
{Colors.YELLOW}> Model:{Colors.ENDC} Amazon Nova Pro
{Colors.YELLOW}> Features:{Colors.ENDC} Retrieval-Augmented Generation (RAG)

{Colors.CYAN}{'═' * 80}{Colors.ENDC}
"""
    print(banner)


def print_section_header(title, icon=">>"):
    """Print a formatted section header."""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{icon} {title}{Colors.ENDC}")
    print(f"{Colors.BLUE}{'─' * 80}{Colors.ENDC}")


def print_success(message):
    """Print success message."""
    print(f"{Colors.GREEN}[SUCCESS] {message}{Colors.ENDC}")


def print_error(message):
    """Print error message."""
    print(f"{Colors.RED}[ERROR] {message}{Colors.ENDC}")


def print_info(message):
    """Print info message."""
    print(f"{Colors.CYAN}[INFO] {message}{Colors.ENDC}")


def print_thinking():
    """Print processing message."""
    print(f"\n{Colors.YELLOW}> Processing your question...{Colors.ENDC}", end='', flush=True)

class BedrockRAGChatbot:
    """
    A chatbot that uses AWS Bedrock's RetrieveAndGenerate API
    to answer questions based on a Knowledge Base.
    """
    
    def __init__(self, knowledge_base_id, model_id='anthropic.claude-3-sonnet-20240229-v1:0', region='us-east-1'):
        """
        Initialize the chatbot with Knowledge Base and model configurations.
        
        Args:
            knowledge_base_id (str): The ID of your Bedrock Knowledge Base
            model_id (str): The foundation model to use for generation
            region (str): AWS region where resources are located
        """
        self.knowledge_base_id = knowledge_base_id
        self.model_id = model_id
        self.region = region
        
        # Initialize Bedrock Agent Runtime client (for retrieval)
        self.bedrock_agent_runtime = boto3.client(
            service_name='bedrock-agent-runtime',
            region_name=region
        )
        
        # Initialize Bedrock Runtime client (for model inference)
        self.bedrock_runtime = boto3.client(
            service_name='bedrock-runtime',
            region_name=region
        )
        
        # Store conversation history
        self.conversation_history = []
        
    def retrieve_and_generate(self, query):
        """
        Retrieve relevant chunks from Knowledge Base and generate answer.
        
        For managed KBs, this uses two steps:
        1. retrieve() - Get relevant chunks from vector database
        2. invoke_model() - Generate answer using retrieved context
        
        Args:
            query (str): The user's question
            
        Returns:
            dict: Response containing answer, citations, and retrieved chunks
        """
        try:
            # Step 1: Retrieve relevant chunks
            retrieval_response = self.bedrock_agent_runtime.retrieve(
                knowledgeBaseId=self.knowledge_base_id,
                retrievalQuery={'text': query}
            )
            
            # Extract retrieved chunks
            retrieved_chunks = []
            context_text = ""
            
            for i, result in enumerate(retrieval_response['retrievalResults']):
                chunk_info = {
                    'content': result['content']['text'],
                    'location': result['location'],
                    'score': result.get('score', 'N/A')
                }
                retrieved_chunks.append(chunk_info)
                
                # Build context for the model
                context_text += f"\n\n--- Document Chunk {i+1} (Score: {chunk_info['score']:.3f}) ---\n"
                context_text += chunk_info['content']
            
            # Step 2: Generate answer using the model with retrieved context
            prompt = f"""You are a helpful AI assistant. Answer the following question based ONLY on the provided context documents. 

If the answer is not in the context, respond with: "The question you asked is not in the scope of our knowledge base, so I cannot answer it."

Context Documents:
{context_text}

Question: {query}

Answer:"""
            
            # Call the model (format depends on model family)
            if 'claude' in self.model_id.lower():
                # Claude format
                body = json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 1000,
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                })
            else:
                # Nova and other models format
                body = json.dumps({
                    "messages": [
                        {
                            "role": "user",
                            "content": [{"text": prompt}]
                        }
                    ],
                    "inferenceConfig": {
                        "max_new_tokens": 1000,
                        "temperature": 0.7
                    }
                })
            
            model_response = self.bedrock_runtime.invoke_model(
                modelId=self.model_id,
                body=body
            )
            
            response_body = json.loads(model_response['body'].read())
            
            # Extract answer based on model format
            if 'claude' in self.model_id.lower():
                answer = response_body['content'][0]['text']
            else:
                # Nova format
                answer = response_body['output']['message']['content'][0]['text']
            
            # Build citations
            citations = []
            for chunk in retrieved_chunks:
                location_info = chunk['location']
                if location_info['type'] == 'S3':
                    s3_location = location_info['s3Location']
                    citations.append({
                        'source': s3_location['uri'],
                        'type': 'S3'
                    })
            
            # Store in conversation history
            self.conversation_history.append({
                'timestamp': datetime.now().isoformat(),
                'query': query,
                'answer': answer,
                'num_chunks': len(retrieved_chunks),
                'has_citations': len(citations) > 0
            })
            
            return {
                'success': True,
                'answer': answer,
                'citations': citations,
                'retrieved_chunks': retrieved_chunks,
                'num_chunks': len(retrieved_chunks)
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            
            return {
                'success': False,
                'error': f'{error_code}: {error_message}',
                'answer': f"Sorry, I encountered an error: {error_message}",
                'citations': [],
                'retrieved_chunks': []
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'answer': f"Sorry, an unexpected error occurred: {str(e)}",
                'citations': [],
                'retrieved_chunks': []
            }
    
    def _parse_response(self, response, query):
        """
        Parse the API response and extract relevant information.
        
        Args:
            response (dict): Raw response from RetrieveAndGenerate API
            query (str): Original query
            
        Returns:
            dict: Parsed response with answer, citations, and chunks
        """
        try:
            # Extract the generated answer
            answer = response['output']['text']
            
            # Extract citations (source documents)
            citations = []
            retrieved_chunks = []
            
            if 'citations' in response:
                for citation in response['citations']:
                    # Extract document references
                    for reference in citation.get('retrievedReferences', []):
                        chunk_info = {
                            'content': reference['content']['text'],
                            'location': reference['location'],
                            'score': reference.get('score', 'N/A')
                        }
                        retrieved_chunks.append(chunk_info)
                        
                        # Add citation info
                        location_info = reference['location']
                        if location_info['type'] == 'S3':
                            s3_location = location_info['s3Location']
                            citations.append({
                                'source': s3_location['uri'],
                                'type': 'S3'
                            })
            
            # Store in conversation history
            self.conversation_history.append({
                'timestamp': datetime.now().isoformat(),
                'query': query,
                'answer': answer,
                'num_chunks': len(retrieved_chunks),
                'has_citations': len(citations) > 0
            })
            
            return {
                'success': True,
                'answer': answer,
                'citations': citations,
                'retrieved_chunks': retrieved_chunks,
                'num_chunks': len(retrieved_chunks)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Error parsing response: {str(e)}',
                'answer': 'Sorry, I received a response but could not parse it.',
                'citations': [],
                'retrieved_chunks': []
            }
    
    def chat(self, query):
        """
        Main chat interface. Process a query and return formatted response.
        
        Args:
            query (str): User's question
            
        Returns:
            dict: Response with answer and metadata
        """
        print_thinking()
        result = self.retrieve_and_generate(query)
        
        if result['success']:
            print(f"\r{Colors.GREEN}[SUCCESS] Retrieved {result['num_chunks']} relevant chunks{Colors.ENDC}" + " " * 20)
        else:
            print(f"\r{Colors.RED}[ERROR] Error occurred{Colors.ENDC}" + " " * 20)
        
        return result
    
    def get_conversation_history(self):
        """Return the conversation history."""
        return self.conversation_history
    
    def export_results(self, filename='chatbot_results.json'):
        """
        Export conversation history and results to a JSON file.
        
        Args:
            filename (str): Output filename
        """
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.conversation_history, f, indent=2, ensure_ascii=False)
        print(f"\n📄 Results exported to: {filename}")


def print_response(response):
    """
    Pretty print a chatbot response with enhanced formatting.
    Handles paragraphs, bullet points, and numbered lists.
    
    Args:
        response (dict): Response from chatbot.chat()
    """
    print(f"\n{Colors.CYAN}{'═' * 80}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.GREEN}ANSWER{Colors.ENDC}")
    print(f"{Colors.CYAN}{'═' * 80}{Colors.ENDC}")
    
    # Get the answer and split into lines
    answer = response['answer']
    lines = answer.split('\n')
    
    # Process each line
    for line in lines:
        line = line.strip()
        
        if not line:  # Empty line = blank line
            print()
            continue
        
        # Check for bold markers (**text**) and remove asterisks
        if '**' in line:
            parts = line.split('**')
            formatted = []
            for i, part in enumerate(parts):
                if i % 2 == 1:  # Odd indices are bold - highlight and remove **
                    formatted.append(f"{Colors.BOLD}{Colors.YELLOW}{part}{Colors.ENDC}")
                else:
                    formatted.append(part)
            line = ''.join(formatted)
        
        # Check for numbered list (1. 2. etc.)
        if len(line) > 3 and line[0].isdigit() and line[1:3] in ['. ', '.)']:
            # Keep numbered list formatting
            print(f"  {Colors.CYAN}{line[:2]}{Colors.ENDC}{line[2:]}")
            continue
        
        # Check for bullet points (-, *, •, ‣)
        if line.startswith(('- ', '* ', '• ', '‣ ')):
            bullet = line[0]
            content = line[2:].strip()
            
            # Process bold in content
            if '**' in content:
                parts = content.split('**')
                formatted = []
                for i, part in enumerate(parts):
                    if i % 2 == 1:
                        formatted.append(f"{Colors.BOLD}{Colors.YELLOW}{part}{Colors.ENDC}")
                    else:
                        formatted.append(part)
                content = ''.join(formatted)
            
            wrapped = wrap_text(content, 72)  # 72 chars (80 - 4 for indent - 4 for bullet)
            print(f"  {Colors.CYAN}{bullet}{Colors.ENDC} {wrapped[0]}")
            for extra_line in wrapped[1:]:
                print(f"    {extra_line}")
            continue
        
        # Regular paragraph - word wrap
        wrapped = wrap_text(line, 74)  # 74 chars (80 - 6 for indent)
        for wrapped_line in wrapped:
            print(f"  {wrapped_line}")
    
    # Print sources (citations)
    if response['citations']:
        print(f"\n{Colors.CYAN}{'═' * 80}{Colors.ENDC}")
        print(f"{Colors.BOLD}{Colors.BLUE}SOURCES ({len(response['citations'])} documents){Colors.ENDC}")
        print(f"{Colors.CYAN}{'═' * 80}{Colors.ENDC}")
        
        # Group citations by unique source
        unique_sources = {}
        for citation in response['citations']:
            source = citation['source']
            filename = source.split('/')[-1]
            if filename not in unique_sources:
                unique_sources[filename] = source
        
        for i, (filename, source) in enumerate(unique_sources.items(), 1):
            print(f"  {Colors.YELLOW}{i}.{Colors.ENDC} {Colors.CYAN}{filename}{Colors.ENDC}")
    
    # Print retrieved chunks
    if response.get('retrieved_chunks'):
        print(f"\n{Colors.CYAN}{'═' * 80}{Colors.ENDC}")
        print(f"{Colors.BOLD}{Colors.BLUE}RETRIEVED CHUNKS ({len(response['retrieved_chunks'])} total){Colors.ENDC}")
        print(f"{Colors.CYAN}{'═' * 80}{Colors.ENDC}")
        
        # Show top 3 chunks
        for i, chunk in enumerate(response['retrieved_chunks'][:3], 1):
            score = chunk['score']
            score_color = Colors.GREEN if score > 0.9 else Colors.YELLOW if score > 0.7 else Colors.RED
            
            print(f"\n  {Colors.BOLD}Chunk {i}{Colors.ENDC} (Relevance: {score_color}{score:.2%}{Colors.ENDC})")
            
            # Show first 150 chars of content
            content = chunk['content'].strip()
            preview = content[:150] + "..." if len(content) > 150 else content
            
            # Indent the preview
            preview_lines = preview.split('\n')
            for line in preview_lines[:3]:  # Max 3 lines
                if line.strip():
                    print(f"  {Colors.CYAN}│{Colors.ENDC} {line.strip()[:76]}")
        
        if len(response['retrieved_chunks']) > 3:
            remaining = len(response['retrieved_chunks']) - 3
            print(f"\n  {Colors.YELLOW}... and {remaining} more chunk(s){Colors.ENDC}")
    
    print(f"\n{Colors.CYAN}{'═' * 80}{Colors.ENDC}\n")


def wrap_text(text, width):
    """
    Wrap text to specified width, breaking at word boundaries.
    
    Args:
        text (str): Text to wrap
        width (int): Maximum line width
        
    Returns:
        list: List of wrapped lines
    """
    words = text.split()
    lines = []
    current_line = []
    current_length = 0
    
    for word in words:
        # Remove ANSI color codes for length calculation
        word_display_length = len(word.replace(Colors.BOLD, '').replace(Colors.ENDC, ''))
        
        if current_length + word_display_length + 1 <= width:
            current_line.append(word)
            current_length += word_display_length + 1
        else:
            if current_line:
                lines.append(' '.join(current_line))
            current_line = [word]
            current_length = word_display_length + 1
    
    if current_line:
        lines.append(' '.join(current_line))
    
    return lines if lines else ['']
    
    if response['citations']:
        print(f"\n{Colors.CYAN}{'═' * 80}{Colors.ENDC}")
        print(f"{Colors.BOLD}{Colors.BLUE}SOURCES ({len(response['citations'])} documents){Colors.ENDC}")
        print(f"{Colors.CYAN}{'═' * 80}{Colors.ENDC}")
        
        # Group citations by unique source
        unique_sources = {}
        for citation in response['citations']:
            source = citation['source']
            filename = source.split('/')[-1]
            if filename not in unique_sources:
                unique_sources[filename] = source
        
        for i, (filename, source) in enumerate(unique_sources.items(), 1):
            print(f"  {Colors.YELLOW}{i}.{Colors.ENDC} {Colors.CYAN}{filename}{Colors.ENDC}")
    
    if response.get('retrieved_chunks'):
        print(f"\n{Colors.CYAN}{'═' * 80}{Colors.ENDC}")
        print(f"{Colors.BOLD}{Colors.BLUE}RETRIEVED CHUNKS ({len(response['retrieved_chunks'])} total){Colors.ENDC}")
        print(f"{Colors.CYAN}{'═' * 80}{Colors.ENDC}")
        
        # Show top 3 chunks
        for i, chunk in enumerate(response['retrieved_chunks'][:3], 1):
            score = chunk['score']
            score_color = Colors.GREEN if score > 0.9 else Colors.YELLOW if score > 0.7 else Colors.RED
            
            print(f"\n  {Colors.BOLD}Chunk {i}{Colors.ENDC} (Relevance: {score_color}{score:.2%}{Colors.ENDC})")
            
            # Show first 150 chars of content
            content = chunk['content'].strip()
            preview = content[:150] + "..." if len(content) > 150 else content
            
            # Indent the preview
            preview_lines = preview.split('\n')
            for line in preview_lines[:3]:  # Max 3 lines
                if line.strip():
                    print(f"  {Colors.CYAN}│{Colors.ENDC} {line.strip()[:76]}")
        
        if len(response['retrieved_chunks']) > 3:
            remaining = len(response['retrieved_chunks']) - 3
            print(f"\n  {Colors.YELLOW}... and {remaining} more chunk(s){Colors.ENDC}")
    
    print(f"\n{Colors.CYAN}{'═' * 80}{Colors.ENDC}\n")


def interactive_mode(chatbot):
    """
    Run the chatbot in interactive CLI mode with enhanced UI.
    
    Args:
        chatbot (BedrockRAGChatbot): Initialized chatbot instance
    """
    print_banner()
    
    print(f"{Colors.BOLD}INTERACTIVE MODE{Colors.ENDC}")
    print(f"\n{Colors.CYAN}Commands:{Colors.ENDC}")
    print(f"  - Type your question and press {Colors.YELLOW}Enter{Colors.ENDC}")
    print(f"  - Type {Colors.YELLOW}'help'{Colors.ENDC} to see example questions")
    print(f"  - Type {Colors.YELLOW}'history'{Colors.ENDC} to view conversation history")
    print(f"  - Type {Colors.YELLOW}'export'{Colors.ENDC} to save results to JSON")
    print(f"  - Type {Colors.YELLOW}'stats'{Colors.ENDC} to see session statistics")
    print(f"  - Type {Colors.YELLOW}'quit'{Colors.ENDC} or {Colors.YELLOW}'exit'{Colors.ENDC} to stop")
    print(f"\n{Colors.CYAN}{'═' * 80}{Colors.ENDC}\n")
    
    while True:
        try:
            # Get user input with colored prompt
            query = input(f"{Colors.BOLD}{Colors.GREEN}You ▶{Colors.ENDC} ").strip()
            
            if not query:
                continue
            
            # Handle commands
            if query.lower() in ['quit', 'exit', 'q']:
                print(f"\n{Colors.YELLOW}Thank you for using AWS Bedrock RAG Chatbot!{Colors.ENDC}")
                print(f"{Colors.CYAN}Session Summary:{Colors.ENDC} {len(chatbot.conversation_history)} questions answered\n")
                break
            
            if query.lower() == 'help':
                print_section_header("Example Questions", ">>")
                examples = [
                    "What is Amazon Bedrock?",
                    "Explain Retrieval-Augmented Generation (RAG)",
                    "What are the security best practices for GenAI?",
                    "How does the AWS Cloud Adoption Framework apply to AI?",
                    "What is Amazon SageMaker Studio?"
                ]
                for i, example in enumerate(examples, 1):
                    print(f"  {Colors.CYAN}{i}.{Colors.ENDC} {example}")
                print()
                continue
            
            if query.lower() == 'stats':
                print_section_header("Session Statistics", ">>")
                history = chatbot.get_conversation_history()
                if history:
                    total_chunks = sum(h['num_chunks'] for h in history)
                    avg_chunks = total_chunks / len(history)
                    with_citations = sum(1 for h in history if h['has_citations'])
                    
                    print(f"  {Colors.YELLOW}Total Questions:{Colors.ENDC} {len(history)}")
                    print(f"  {Colors.YELLOW}Total Chunks Retrieved:{Colors.ENDC} {total_chunks}")
                    print(f"  {Colors.YELLOW}Average Chunks per Question:{Colors.ENDC} {avg_chunks:.1f}")
                    print(f"  {Colors.YELLOW}Questions with Citations:{Colors.ENDC} {with_citations}/{len(history)}")
                else:
                    print(f"  {Colors.CYAN}No questions asked yet!{Colors.ENDC}")
                print()
                continue
            
            if query.lower() == 'history':
                history = chatbot.get_conversation_history()
                print_section_header(f"Conversation History ({len(history)} messages)", ">>")
                
                if history:
                    for i, entry in enumerate(history[-5:], 1):  # Show last 5
                        timestamp = entry['timestamp'].split('T')[1].split('.')[0]
                        print(f"\n  {Colors.BOLD}[{timestamp}] Q{len(history)-5+i}:{Colors.ENDC}")
                        print(f"  {Colors.CYAN}Q:{Colors.ENDC} {entry['query'][:70]}...")
                        print(f"  {Colors.CYAN}A:{Colors.ENDC} {entry['answer'][:70]}...")
                        print(f"  {Colors.YELLOW}Chunks:{Colors.ENDC} {entry['num_chunks']}")
                    
                    if len(history) > 5:
                        print(f"\n  {Colors.YELLOW}... showing last 5 of {len(history)} messages{Colors.ENDC}")
                else:
                    print(f"  {Colors.CYAN}No conversation history yet!{Colors.ENDC}")
                print()
                continue
            
            if query.lower() == 'export':
                chatbot.export_results()
                continue
            
            # Process the query
            response = chatbot.chat(query)
            print_response(response)
            
        except KeyboardInterrupt:
            print(f"\n\n{Colors.YELLOW}Interrupted! Goodbye!{Colors.ENDC}\n")
            break
        except Exception as e:
            print_error(f"Unexpected error: {e}")
            print()


def run_test_questions(chatbot, questions):
    """
    Run a batch of test questions and collect results with enhanced UI.
    
    Args:
        chatbot (BedrockRAGChatbot): Initialized chatbot instance
        questions (list): List of test questions
        
    Returns:
        list: Results for each question
    """
    results = []
    
    print(f"\n{Colors.CYAN}{'═' * 80}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.YELLOW}RUNNING TEST SUITE{Colors.ENDC}")
    print(f"{Colors.CYAN}{'═' * 80}{Colors.ENDC}")
    print(f"\n{Colors.CYAN}Total Questions:{Colors.ENDC} {len(questions)}")
    print(f"{Colors.CYAN}Expected Duration:{Colors.ENDC} ~{len(questions) * 60} seconds\n")
    
    for i, question in enumerate(questions, 1):
        print(f"\n{Colors.BLUE}{'═' * 80}{Colors.ENDC}")
        print(f"{Colors.BOLD}{Colors.GREEN}Question {i}/{len(questions)}{Colors.ENDC}")
        print(f"{Colors.BLUE}{'═' * 80}{Colors.ENDC}")
        print(f"{Colors.CYAN}Q:{Colors.ENDC} {question}\n")
        
        response = chatbot.chat(question)
        print_response(response)
        
        results.append({
            'question_number': i,
            'question': question,
            'response': response
        })
        
        # Progress indicator
        progress = (i / len(questions)) * 100
        bar_length = 40
        filled = int(bar_length * i / len(questions))
        bar = '█' * filled + '░' * (bar_length - filled)
        print(f"{Colors.YELLOW}Progress: [{bar}] {progress:.0f}%{Colors.ENDC}\n")
    
    return results


def main():
    """
    Main function to run the chatbot with enhanced UI.
    
    Usage:
        python chatbot.py
    """
    
    # ============================================================================
    # CONFIGURATION
    # ============================================================================
    
    KNOWLEDGE_BASE_ID = 'U2CPFCOLJU'  # genai-docs-kb-areej
    MODEL_ID = 'amazon.nova-pro-v1:0'
    REGION = 'us-east-1'
    
    # ============================================================================
    
    # Check if KB ID is configured
    if KNOWLEDGE_BASE_ID == 'YOUR_KB_ID_HERE':
        print_error("Please update KNOWLEDGE_BASE_ID in the script!")
        print_info("To get your Knowledge Base ID, run:")
        print("  aws bedrock-agent list-knowledge-bases --region us-east-1")
        return
    
    # Initialize chatbot
    print(f"\n{Colors.YELLOW}> Initializing AWS Bedrock RAG Chatbot...{Colors.ENDC}")
    print(f"{Colors.CYAN}   Knowledge Base ID: {KNOWLEDGE_BASE_ID}{Colors.ENDC}")
    print(f"{Colors.CYAN}   Model: {MODEL_ID}{Colors.ENDC}")
    print(f"{Colors.CYAN}   Region: {REGION}{Colors.ENDC}")
    
    try:
        chatbot = BedrockRAGChatbot(
            knowledge_base_id=KNOWLEDGE_BASE_ID,
            model_id=MODEL_ID,
            region=REGION
        )
        print_success("Chatbot initialized successfully!\n")
    except Exception as e:
        print_error(f"Failed to initialize chatbot: {e}")
        return
    
    # Run in interactive mode
    interactive_mode(chatbot)
    
    # Export results before exiting
    if chatbot.conversation_history:
        export_choice = input(f"\n{Colors.CYAN}Save conversation history? (y/n):{Colors.ENDC} ").strip().lower()
        if export_choice == 'y':
            chatbot.export_results()
            print_success("Conversation saved!")
    
    print(f"\n{Colors.GREEN}{'═' * 80}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.GREEN}Thank you for using AWS Bedrock RAG Chatbot!{Colors.ENDC}")
    print(f"{Colors.GREEN}{'═' * 80}{Colors.ENDC}\n")


if __name__ == '__main__':
    main()
