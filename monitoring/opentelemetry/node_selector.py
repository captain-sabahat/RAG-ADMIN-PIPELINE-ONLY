# Per-node tracing enable/disable
"""
OpenTelemetry Node Selector - Per-Node Tracing Config
------------------------------------------------------
Selectively enable/disable tracing per pipeline node.
"""
from typing import Dict, List

class NodeSelector:
    def __init__(self, config: Dict[str, bool] = None):
        self.enabled_nodes = config or {
            "ingestion": True,      # Low latency impact
            "preprocessing": True,  # Low impact
            "chunking": False,      # Medium impact - disabled
            "embedding": False,     # High impact - DISABLED
            "vectordb_upsert": False  # Critical - DISABLED
        }

    def is_enabled(self, node_name: str) -> bool:
        """Check if tracing is enabled for node"""
        return self.enabled_nodes.get(node_name, False)

    def enable_node(self, node_name: str):
        """Enable tracing for specific node"""
        self.enabled_nodes[node_name] = True
        print(f"[OTEL] Enabled tracing for {node_name}")

    def disable_node(self, node_name: str):
        """Disable tracing for specific node"""
        self.enabled_nodes[node_name] = False
        print(f"[OTEL] Disabled tracing for {node_name}")

    def get_enabled_nodes(self) -> List[str]:
        """Get list of nodes with tracing enabled"""
        return [node for node, enabled in self.enabled_nodes.items() if enabled]

    def auto_configure(self, latency_data: Dict[str, float], threshold_ms: float = 50):
        """Auto-configure based on latency data"""
        for node_name, latency in latency_data.items():
            if latency > threshold_ms:
                self.disable_node(node_name)
            else:
                self.enable_node(node_name)

# [PRODUCTION]: Add dynamic runtime adjustment, cost tracking
