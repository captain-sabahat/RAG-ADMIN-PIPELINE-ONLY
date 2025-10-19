"""
vectordb_upsert_node.py
-----------------------
Upserts generated embeddings into the configured vector database.

[DEPLOYMENT COMMENT]: Add async/batched/bulk upsert for throughput.
[PRODUCTION COMMENT]: Audit each upsert, log failed inserts, ensure durability.
"""
from ...tools.factory import get_tool

class VectorDbUpsertNode:
    def __init__(self, config):
        self.client = get_tool("vectordb", config["provider"], config)

    def run(self, embeddings):
        result = self.client.upsert_many(embeddings)  # [DEPLOYMENT]: Use batch upsert when available
        # [PRODUCTION COMMENT]: Log success per document/file for traceability
        return result

# [TESTING COMMENT]: Inject DB mock/fake to verify upsert logic.
