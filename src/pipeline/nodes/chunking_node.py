"""
chunking_node.py
----------------
Chunks pre-processed data into manageable parts for embedding generation.
Uses swappable chunking strategies as per configuration.

[DEPLOYMENT COMMENT]: Introduce resource-aware and async chunking for big data.
[PRODUCTION COMMENT]: Monitor chunk distribution (size, overlap).
"""
from ...tools.factory import get_tool

class ChunkingNode:
    def __init__(self, config):
        self.chunker = get_tool("chunking", config['strategy'], config)
        
    def run(self, data_blobs):
        all_chunks = []
        for blob in data_blobs:
            # Return list of chunks for each document
            chunks = self.chunker.chunk(blob)
            all_chunks.extend(chunks)
        return all_chunks

# [TESTING COMMENT]: Mock data to validate chunk size and boundaries.
