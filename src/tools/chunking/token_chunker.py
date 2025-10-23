"""
token_chunker.py >>> TikToken / HF Tokenizers (async)
----------------
Token-based chunking for embedding model limits.
[DEPLOYMENT]: Use TikToken/HF tokenizer real implementation.
[PRODUCTION]: Track and avoid breaking word boundaries.
"""
from ..base_tool import BaseTool

class TokenChunker(BaseTool):
    def chunk(self, text):
        # Simple: split into chunks of 100 'words'
        words = text.split()
        chunk_size = 100
        return [' '.join(words[i:i+chunk_size]) for i in range(0, len(words), chunk_size)]
