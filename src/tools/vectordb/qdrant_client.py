"""
qdrant_client.py >>> Qdrant (async with connection pooling)
----------------
Qdrant vector database client for inserting and searching vectors.
[DEPLOYMENT]: Use connection pool, error handling, batch upserts.
[PRODUCTION]: Audit, durability checks.
"""
from ..base_tool import BaseTool
from qdrant_client import QdrantClient as QdrantRawClient
import os

class QdrantClient(BaseTool):
    def __init__(self, config):
        super().__init__(config)
        self.client = QdrantRawClient(
            host=os.environ.get("QDRANT_HOST", "localhost"),
            port=int(os.environ.get("QDRANT_PORT", 6333)),
            api_key=os.environ.get("QDRANT_API_KEY", None)
        )
        self.collection_name = os.environ.get("QDRANT_COLLECTION_NAME", "rag_embeddings")

    def upsert_many(self, embeddings):
        points = [{
            "id": i,
            "vector": emb["embedding"],
            "payload": {"chunk": emb["chunk"]}
        } for i, emb in enumerate(embeddings)]
        self.client.upsert(collection_name=self.collection_name, points=points)
        return {"upserted": len(points)}
