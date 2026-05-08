import os
import tree_sitter_python as tspython
import tree_sitter_javascript as tsjavascript
import tree_sitter_java as tsjava
import tree_sitter_html as tshtml
import tree_sitter_css as tscss
import tree_sitter_typescript as tstypescript
import tree_sitter_kotlin as tskotlin
from tree_sitter import Language, Parser
from typing import List, Dict

# 1. Load the languages we want to support right now

PY_LANGUAGE = Language(tspython.language())
JS_LANGUAGE = Language(tsjavascript.language())
JAVA_LANGUAGE = Language(tsjava.language())
HTML_LANGUAGE = Language(tshtml.language())
CSS_LANGUAGE = Language(tscss.language())
TS_LANGUAGE = Language(tstypescript.language_typescript())
TSX_LANGUAGE = Language(tstypescript.language_tsx())
KT_LANGUAGE = Language(tskotlin.language())

# 2. Map file extensions to their corresponding Tree-sitter language and node types to extract
LANGUAGE_MAP = {
    '.py': {
        'language': PY_LANGUAGE,
        'chunk_node_types': [
            'function_definition',
            'class_definition'
        ]
    },

    '.js': {
        'language': JS_LANGUAGE,
        'chunk_node_types': [
            'function_declaration',
            'lexical_declaration',
            'class_declaration'
        ]
    },

    '.java': {
        'language': JAVA_LANGUAGE,
        'chunk_node_types': [
            'class_declaration',
            'method_declaration',
            'interface_declaration'
        ]
    },

    '.html': {
        'language': HTML_LANGUAGE,
        'chunk_node_types': [
            'element'
        ]
    },

    '.css': {
        'language': CSS_LANGUAGE,
        'chunk_node_types': [
            'rule_set',
            'media_statement'
        ]
    },

    '.ts': {
        'language': TS_LANGUAGE,
        'chunk_node_types': [
            'function_declaration',
            'class_declaration',
            'interface_declaration',
            'type_alias_declaration'
        ]
    },

    '.tsx': {
        'language': TSX_LANGUAGE,
        'chunk_node_types': [
            'function_declaration',
            'class_declaration',
            'interface_declaration',
            'jsx_element'
        ]
    },

    '.kt': {
        'language': KT_LANGUAGE,
        'chunk_node_types': [
            'class_declaration',
            'function_declaration',
            'object_declaration'
        ]
    }
}

def chunk_code_with_ast(file_path: str, content: bytes, ext: str) -> List[Dict]:
    """
    Parses the code using Tree-sitter and returns chunks of code (functions/classes).
    Falls back to simple chunking if the language isn't supported or parsing fails.
    """
    if ext not in LANGUAGE_MAP:
        # Fallback for languages we haven't mapped yet: simple line splitting
        # For example, split every 50 lines.
        return fallback_chunking(file_path, content.decode('utf-8', errors='ignore'))
    
    lang_info = LANGUAGE_MAP[ext]
    parser = Parser(lang_info['language'])
    
    # Parse the code into an Abstract Syntax Tree (AST)
    tree = parser.parse(content)
    
    chunks = []
    
    # We use a cursor to walk the AST
    cursor = tree.walk()
    
    # A simple recursive function to find our target nodes (functions, classes)
    def traverse_tree(node):
        if node.type in lang_info['chunk_node_types']:
            # We found a chunk! Get the text for this node
            chunk_text = content[node.start_byte:node.end_byte].decode('utf-8', errors='ignore')
            
            chunks.append({
                'path': file_path,
                'chunk_type': node.type,
                'start_line': node.start_point.row + 1,
                'end_line': node.end_point.row + 1,
                'content': chunk_text
            })
            
            # Note: We might not want to traverse *inside* the class if we just want the whole class as a chunk.
            # But for large classes, we might want to extract their methods separately.
            # For simplicity, we just grab the whole node and don't go deeper inside it.
            return
            
        # Continue exploring children
        for child in node.children:
            traverse_tree(child)

    traverse_tree(tree.root_node)
    
    # If the file had no functions/classes (e.g., just global variables), we fallback
    if not chunks:
        return fallback_chunking(file_path, content.decode('utf-8', errors='ignore'))
        
    return chunks

def fallback_chunking(file_path: str, content: str, max_lines: int = 50) -> List[Dict]:
    """Simple chunking that groups lines together when AST is not available."""
    lines = content.split('\n')
    chunks = []
    
    for i in range(0, len(lines), max_lines):
        chunk_text = '\n'.join(lines[i:i + max_lines])
        if chunk_text.strip():
            chunks.append({
                'path': file_path,
                'chunk_type': 'text_block',
                'start_line': i + 1,
                'end_line': min(i + max_lines, len(lines)),
                'content': chunk_text
            })
            
    return chunks

if __name__ == "__main__":
    # Test the parser!
    
    # Let's create a fake python file in memory
    sample_python_code = b"""
import math

class Calculator:
    def __init__(self):
        self.value = 0
        
    def add(self, x, y):
        \"\"\"Adds two numbers.\"\"\"
        return x + y

def greet(name):
    print(f"Hello, {name}")
"""
    
    print("Testing Tree-sitter Parser on Sample Python Code:")
    print("-" * 40)
    
    chunks = chunk_code_with_ast("fake_math.py", sample_python_code, ".py")
    
    for i, chunk in enumerate(chunks):
        print(f"\n--- Chunk {i+1} ---")
        print(f"Type: {chunk['chunk_type']}")
        print(f"Lines: {chunk['start_line']} to {chunk['end_line']}")
        print("Content:")
        print(chunk['content'])
