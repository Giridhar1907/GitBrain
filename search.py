from vector_store import collection

def search_codebase(query: str, top_k: int = 3):
    """
    Takes a plain English question, converts it to an embedding vector,
    and asks ChromaDB to find the `top_k` most mathematically similar code chunks.
    """
    print(f"\n[*] Searching for: '{query}'")
    
    # ChromaDB does the heavy lifting! We just pass the text query.
    results = collection.query(
        query_texts=[query],
        n_results=top_k
    )
    
    # Results come back as lists of lists. We'll format them nicely.
    documents = results['documents'][0]
    metadatas = results['metadatas'][0]
    distances = results['distances'][0] # Distance represents how 'far' the meaning is
    
    print(f"\n--- Found {len(documents)} relevant chunks ---")
    
    for i in range(len(documents)):
        meta = metadatas[i]
        print(f"\n[+] Result #{i+1} (Similarity Score: {distances[i]:.4f})")
        print(f"File: {meta['path']} | Lines: {meta['start_line']}-{meta['end_line']}")
        print("Code snippet:")
        print("-" * 40)
        # Print just the first 300 chars to avoid flooding the console
        snippet = documents[i]
        print(snippet[:300] + ("..." if len(snippet) > 300 else ""))
        print("-" * 40)
        
    return results

if __name__ == "__main__":
    # Let's test our semantic search!
    # Remember, we indexed the 'typing_extensions' repo.
    test_query = "How is TypeAlias defined?"
    search_codebase(test_query)
