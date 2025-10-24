# Monitor & auto-disable high-latency monitoring
"""
Latency monitoring and auto-disable logic
"""
import time
from typing import Dict, Tuple

class LatencyMonitor:
    def __init__(self, critical_threshold_ms: float = 100):
        self.critical_threshold = critical_threshold_ms
        self.node_latencies = {}
        self.monitoring_disabled = {}

    def check_and_disable(self, node_name: str, latency_ms: float) -> bool:
        """Check if monitoring should be disabled for this node"""
        if node_name not in self.node_latencies:
            self.node_latencies[node_name] = []
        
        self.node_latencies[node_name].append(latency_ms)
        
        # Calculate moving average
        recent = self.node_latencies[node_name][-10:]  # Last 10 samples
        avg_latency = sum(recent) / len(recent)
        
        # Auto-disable if consistently slow
        if avg_latency > self.critical_threshold:
            self.monitoring_disabled[node_name] = True
            print(f"[LatencyMonitor] Disabled monitoring on {node_name}: avg latency {avg_latency:.1f}ms")
            return True
        
        return False

    def should_trace(self, node_name: str) -> bool:
        """Check if node should be traced"""
        return not self.monitoring_disabled.get(node_name, False)

    def get_report(self) -> Dict:
        """Get latency report"""
        report = {}
        for node_name, latencies in self.node_latencies.items():
            report[node_name] = {
                "avg": sum(latencies) / len(latencies),
                "max": max(latencies),
                "min": min(latencies),
                "disabled": self.monitoring_disabled.get(node_name, False)
            }
        return report

# [PRODUCTION]: Send to dashboards, trigger alerts
