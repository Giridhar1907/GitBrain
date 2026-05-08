import os
import shutil
from git import Repo
from typing import List, Dict

# Extensions of files we want to index
SUPPORTED_EXTENSIONS = {
    '.py', '.js', '.ts', '.html', '.css', '.java', '.go', '.cpp', '.c', '.h', '.md', '.txt'
}

# Directories to ignore
IGNORE_DIRS = {
    '.git', 'node_modules', 'venv', 'env', '__pycache__', 'dist', 'build', '.idea', '.vscode'
}

import stat

def remove_readonly(func, path, _):
    """Clear the readonly bit and reattempt the removal"""
    os.chmod(path, stat.S_IWRITE)
    func(path)

def clone_repository(repo_url: str, clone_dir: str) -> str:
    """Clones a GitHub repository into a local directory."""
    if os.path.exists(clone_dir):
        print(f"Directory {clone_dir} already exists. Cleaning up...")
        shutil.rmtree(clone_dir, onerror=remove_readonly)
        
    print(f"Cloning {repo_url} into {clone_dir}...")
    Repo.clone_from(repo_url, clone_dir)
    print("Clone complete.")
    return clone_dir

def get_code_files(repo_path: str) -> List[Dict[str, str]]:
    """
    Walks through the repository directory and extracts content from supported file types.
    Returns a list of dictionaries containing file path and content.
    """
    documents = []
    
    for root, dirs, files in os.walk(repo_path):
        # Modify dirs in-place to prevent walking into ignored directories
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        
        for file in files:
            ext = os.path.splitext(file)[1].lower()
            if ext in SUPPORTED_EXTENSIONS:
                file_path = os.path.join(root, file)
                
                try:
                    # Read the content of the file
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        
                        # Store the relative path to keep it clean
                        rel_path = os.path.relpath(file_path, repo_path)
                        documents.append({
                            'path': rel_path,
                            'content': content
                        })
                except Exception as e:
                    print(f"Could not read file {file_path}: {e}")
                    
    return documents

if __name__ == "__main__":
    # Test our ingest script with a sample repository
    test_repo = "https://github.com/tiangolo/fastapi" # A famous, clean repository
    temp_dir = "./repo_clone_temp"
    
    try:
        # 1. Clone
        clone_repository(test_repo, temp_dir)
        
        # 2. Extract
        docs = get_code_files(temp_dir)
        
        print(f"\nSuccessfully extracted {len(docs)} files!")
        if docs:
            print("\nExample of the first file extracted:")
            print("-" * 40)
            print(f"File: {docs[0]['path']}")
            print(f"Content length: {len(docs[0]['content'])} characters")
            print("Preview:")
            print(docs[0]['content'][:200] + "...")
            print("-" * 40)
            
    finally:
        # Cleanup
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, onerror=remove_readonly)
            print("Cleanup complete.")
