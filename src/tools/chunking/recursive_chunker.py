"""
recursive_chunker.py >>> LangChain / Semantic / Custom (async)
--------------------
Chunks text into fixed-length overlapping chunks for embedding.
[DEPLOYMENT]: Use langchain/semantic chunker, make async.
[PRODUCTION]: Support resource usage adaptation.
"""
from ..base_tool import BaseTool

class RecursiveChunker(BaseTool):
    def chunk(self, text, chunk_size=500, overlap=50):
        return [text[i:i+chunk_size] for i in range(0, len(text), chunk_size-overlap)]
