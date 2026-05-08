import os
import time
from dotenv import load_dotenv

# Import our previous work!
from ingest import clone_repository, get_code_files
from parse import chunk_code_with_ast
from vector_store import collection

def index_repository(repo_url: str):
    """
    The main pipeline:
    1. Clone repo -> 2. Read files -> 3. AST Chunking -> 4. Embed & Store in DB
    """
    temp_dir = "./repo_clone_temp"
    
    print("[*] Starting Indexing Pipeline...")
    
    # Step 1: Clone
    clone_repository(repo_url, temp_dir)
    
    # Step 2: Read files
    docs = get_code_files(temp_dir)
    print(f"[*] Found {len(docs)} supported files.")
    
    # Step 3: Parse and Chunk
    all_chunks = []
    for doc in docs:
        file_path = doc['path']
        content_str = doc['content']
        ext = os.path.splitext(file_path)[1].lower()
        
        # We need bytes for Tree-sitter
        content_bytes = content_str.encode('utf-8', errors='ignore')
        
        # Chunk it!
        chunks = chunk_code_with_ast(file_path, content_bytes, ext)
        all_chunks.extend(chunks)
        
    print(f"[*] Split into {len(all_chunks)} semantic chunks using Tree-sitter.")
    
    # Step 4: Embed and Store
    # We add them in batches so we don't hit API rate limits or memory limits
    batch_size = 100
    
    print(f"[*] Storing embeddings in ChromaDB (Batch Size: {batch_size})...")
    
    for i in range(0, len(all_chunks), batch_size):
        batch = all_chunks[i:i + batch_size]
        
        # We need to prepare data in the format ChromaDB expects
        documents = [chunk['content'] for chunk in batch]
        # Metadata helps us know WHERE the code came from (file path, line numbers)
        metadatas = [{
            "path": chunk['path'],
            "chunk_type": chunk['chunk_type'],
            "start_line": chunk['start_line'],
            "end_line": chunk['end_line']
        } for chunk in batch]
        
        # Every chunk needs a unique ID
        ids = [f"{chunk['path']}_{chunk['start_line']}_{chunk['end_line']}_{j}" for j, chunk in enumerate(batch)]
        
        # Add to the database! (Chroma automatically calls Gemini to embed the text)
        try:
            collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            print(f"    [+] Stored batch {i//batch_size + 1} (Chunks {i} to {i+len(batch)})")
            
            # Small delay to respect API rate limits
            time.sleep(1)
            
        except Exception as e:
            print(f"    [-] Error storing batch: {e}")
            
    print("[*] Indexing Complete!")
    print(f"Total chunks in database: {collection.count()}")

if __name__ == "__main__":
    # Let's test it with a very small, clean repository so it's fast
    # A tiny popular Python utility repo: requests or similar, but let's use a very small one
    test_repo = "https://github.com/encode/httpx" # Still a bit big, but okay
    
    # Actually, for speed, let's use a tiny repo like an example repo
    tiny_repo = "https://github.com/octocat/Hello-World"
    # Wait, Hello-World has no code. Let's use a small library.
    # Flask is big. Let's try typing-extensions
    small_repo = "https://github.com/python/typing_extensions"
    
    print("Testing Pipeline on:", small_repo)
    index_repository(small_repo)
