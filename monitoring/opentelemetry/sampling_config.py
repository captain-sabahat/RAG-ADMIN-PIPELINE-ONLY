# Sampling rate configuration
"""
Sampling configuration per node
"""
class SamplingConfig:
    def __init__(self):
        self.node_rates = {
            "ingestion": 0.1,      # Low latency impact
            "preprocessing": 0.05,  # Medium impact
            "chunking": 0.05,
            "embedding": 0.0,       # Disabled - high latency
            "vectordb_upsert": 0.0  # Disabled - performance critical
        }

    def get_rate(self, node_name: str) -> float:
        return self.node_rates.get(node_name, 0.1)

# [DEPLOYMENT]: Make configurable via YAML
