"""
openai_embeddings.py >>> OpenAI (async with batching)
--------------------
Sends text to OpenAI's embedding endpoint, returns embedding vectors.
[DEPLOYMENT]: Batch requests, async support, cost logging.
[PRODUCTION]: Robust error handling, model switching, retries.
"""
from ..base_tool import BaseTool
import openai
import os

class OpenAIEmbedder(BaseTool):
    def embed(self, chunk):
        api_key = os.environ.get("OPENAI_API_KEY")
        model = os.environ.get("OPENAI_EMBEDDING_MODEL", "text-embedding-3-large")
        # Development: Single-call, no batching.
        try:
            resp = openai.embeddings.create(input=[chunk], model=model, api_key=api_key)
            return resp.data[0].embedding
        except Exception as e:
            raise RuntimeError(f"Embedding failed: {str(e)}")
