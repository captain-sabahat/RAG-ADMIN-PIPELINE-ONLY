# VictoriaMetrics (Prometheus replacement)
"""
VictoriaMetrics Integration (10x compression, 3x less memory)
-------------------------------------------------------------
Replaces Prometheus for cost-efficient metrics collection.
"""
from .metrics_collector import VictoriaMetricsCollector
from .vm_client import VictoriaMetricsClient

__all__ = ["VictoriaMetricsCollector", "VictoriaMetricsClient"]
