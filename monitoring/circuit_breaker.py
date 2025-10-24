# Circuit breaker implementation
"""
Advanced Circuit Breaker with Latency Awareness
"""
import time
import asyncio
from typing import Dict, Callable

class AdvancedCircuitBreaker:
    def __init__(self, latency_threshold_ms: float = 100):
        self.failures = []
        self.node_states = {}
        self.latency_threshold = latency_threshold_ms
        self.latency_history = {}

    async def evaluate_async(self, node_name: str, node_instance, error, latency_ms: float):
        """Evaluate node with latency monitoring"""
        import traceback
        import os
        
        # Track latency
        if node_name not in self.latency_history:
            self.latency_history[node_name] = []
        self.latency_history[node_name].append(latency_ms)
        
        # Check if latency exceeds threshold
        if latency_ms > self.latency_threshold:
            print(f"[CircuitBreaker] {node_name} exceeded latency threshold: {latency_ms}ms")
            # [PRODUCTION]: Disable monitoring on this node to avoid cascading latency
        
        node_module = getattr(node_instance, "__module__", str(type(node_instance)))
        node_dir = os.path.dirname(node_module.replace(".", "/"))
        tb = traceback.format_exc()
        
        error_record = {
            "node": node_name,
            "directory": node_dir,
            "error_type": type(error).__name__,
            "error_msg": str(error),
            "latency_ms": latency_ms,
            "traceback": tb
        }
        self.failures.append(error_record)
        self.node_states[node_name] = "break"

    def auto_disable_monitoring(self, node_name: str) -> bool:
        """Auto-disable monitoring if node latency is too high"""
        if node_name not in self.latency_history:
            return False
        
        avg_latency = sum(self.latency_history[node_name]) / len(self.latency_history[node_name])
        if avg_latency > self.latency_threshold * 1.5:
            print(f"[CircuitBreaker] Auto-disabling monitoring on {node_name}")
            return True
        return False

# [PRODUCTION]: Add to node wrapper, integrate with latency_monitor.py
