import os
from dotenv import load_dotenv
from groq import Groq

# Import our awesome semantic search!
from search import search_codebase

# Load Environment Variables
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("Please set GROQ_API_KEY in your .env file!")

# Initialize the Groq Client (Fastest LLM API right now!)
client = Groq(api_key=GROQ_API_KEY)

def generate_answer(user_question: str):
    print(f"\n[*] Thinking about: '{user_question}'")
    
    # 1. RETRIEVE: Get the most relevant code chunks using the function we wrote in Phase 4!
    # We will get the top 10 chunks to give the LLM plenty of context.
    search_results = search_codebase(user_question, top_k=10)
    documents = search_results['documents'][0]
    metadatas = search_results['metadatas'][0]
    
    # 2. AUGMENT: Combine the retrieved chunks into one big context string
    context_blocks = []
    for i in range(len(documents)):
        meta = metadatas[i]
        code = documents[i]
        # Format it nicely so the LLM knows where it came from
        block = f"File: {meta['path']} (Lines {meta['start_line']}-{meta['end_line']})\n```\n{code}\n```"
        context_blocks.append(block)
        
    context_string = "\n\n".join(context_blocks)
    
    prompt = f"""You are a world-class, Senior Principal Software Engineer. 
Your goal is to answer the user's question with deep technical accuracy based STRICTLY on the provided Code Context.

Instructions:
1. Think step-by-step before answering.
2. If the context does not contain the answer, say "I cannot find the exact answer in the provided codebase context, but here is my best analysis..."
3. Cite the file names and line numbers when referencing code.
4. Provide clear, detailed, and well-formatted markdown explanations.
5. If the user asks for a high-level overview, summarize the architecture based on the provided chunks.

CODE CONTEXT:
{context_string}

USER QUESTION:
{user_question}

ANSWER:"""

    print("\n[*] Sending combined context to Groq LLM...")

    # 3. GENERATE: Send it to Groq! We'll use Llama-3-70b for incredible coding intelligence.
    response = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        model="llama-3.3-70b-versatile", # Free and super powerful!
        temperature=0.2, # Keep it strictly factual
        max_tokens=1024,
    )
    
    answer = response.choices[0].message.content
    
    print("\n" + "="*60)
    print("FINAL ANSWER:")
    print("="*60)
    print(answer)
    print("="*60 + "\n")
    
    return answer

if __name__ == "__main__":
    # Test our RAG pipeline!
    question = "How is TypeAlias defined?"
    generate_answer(question)
