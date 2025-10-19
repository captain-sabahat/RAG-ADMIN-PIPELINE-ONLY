"""
embedding_node.py
-----------------
Generates embeddings for each chunk using a pluggable embedding service.

[DEPLOYMENT COMMENT]: Add async/batched processing, error recovery, and cost logging.
[PRODUCTION COMMENT]: Track and report embedding success/failure for admin follow-up.
"""
from ...tools.factory import get_tool

class EmbeddingNode:
    def __init__(self, config):
        self.embedder = get_tool("embeddings", config["provider"], config)
        # [DEPLOYMENT COMMENT]: Support for batch/parallel embedding, retries.

    def run(self, chunks):
        embeddings, failed_chunks = [], []
        for chunk in chunks:
            try:
                embedded = self.embedder.embed(chunk)
                embeddings.append({"chunk": chunk, "embedding": embedded})
            except Exception as e:
                # [PRODUCTION COMMENT]: Log and return failed chunks for admin
                failed_chunks.append(chunk)
        if failed_chunks:
            print(f"WARNING: Failed to embed {len(failed_chunks)} chunks.")  # [DEPLOYMENT]: Replace with logging
        return embeddings

# [TESTING COMMENT]: Mock embedding service, simulate failures.
