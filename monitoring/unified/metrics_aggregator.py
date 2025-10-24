# Unified metrics collection
"""
Centralized metrics aggregation and storage
"""
from collections import defaultdict
from typing import Dict, List

class MetricsAggregator:
    def __init__(self):
        self.per_node_metrics = defaultdict(dict)
        self.global_metrics = {}

    def aggregate_node_metrics(self, node_name: str, metrics: Dict) -> Dict:
        """Aggregate metrics for a specific node"""
        self.per_node_metrics[node_name].update(metrics)
        return self.per_node_metrics[node_name]

    def aggregate_global_metrics(self, metrics: Dict) -> Dict:
        """Aggregate global pipeline metrics"""
        self.global_metrics.update(metrics)
        return self.global_metrics

    def get_summary(self) -> Dict:
        """Get aggregated summary of all metrics"""
        return {
            "per_node": dict(self.per_node_metrics),
            "global": self.global_metrics,
            "health": self._calculate_health()
        }

    def _calculate_health(self) -> str:
        """Calculate overall health status"""
        errors = sum(m.get("error_count", 0) for m in self.per_node_metrics.values())
        if errors > 10:
            return "critical"
        elif errors > 5:
            return "warning"
        else:
            return "healthy"

# [PRODUCTION]: Persist to time-series DB, add predictive alerts
