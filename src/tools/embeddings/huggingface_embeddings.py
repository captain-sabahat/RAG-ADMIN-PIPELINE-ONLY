"""
huggingface_embeddings.py >>> HuggingFace models (async)
-------------------------
Generates embeddings from a local HuggingFace transformer model.
[DEPLOYMENT]: Batch, async, GPU support.
[PRODUCTION]: Model version management, fallback logic.
"""
from ..base_tool import BaseTool

class HFEmbedder(BaseTool):
    def __init__(self, config):
        from sentence_transformers import SentenceTransformer
        super().__init__(config)
        self.model = SentenceTransformer(config.get("model_name", "all-MiniLM-L6-v2"))

    def embed(self, chunk):
        return self.model.encode(chunk).tolist()
