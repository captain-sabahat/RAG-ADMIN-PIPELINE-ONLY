# Metrics exporters
"""
VictoriaMetrics Exporters - Prometheus Format Export
-----------------------------------------------------
Export metrics in Prometheus-compatible format.
"""
from typing import Dict, List
import time

class PrometheusExporter:
    def __init__(self):
        self.metrics = []

    def export_counter(self, name: str, value: float, labels: Dict[str, str] = None):
        """Export counter metric"""
        metric = self._format_metric(name, value, labels, "counter")
        self.metrics.append(metric)

    def export_gauge(self, name: str, value: float, labels: Dict[str, str] = None):
        """Export gauge metric"""
        metric = self._format_metric(name, value, labels, "gauge")
        self.metrics.append(metric)

    def export_histogram(self, name: str, buckets: Dict[float, int], labels: Dict[str, str] = None):
        """Export histogram metric"""
        for le, count in buckets.items():
            bucket_labels = {**(labels or {}), "le": str(le)}
            metric = self._format_metric(f"{name}_bucket", count, bucket_labels, "histogram")
            self.metrics.append(metric)

    def _format_metric(self, name: str, value: float, labels: Dict = None, metric_type: str = "gauge") -> str:
        """Format metric in Prometheus exposition format"""
        labels_str = ""
        if labels:
            labels_str = "{" + ",".join([f'{k}="{v}"' for k, v in labels.items()]) + "}"
        
        timestamp = int(time.time() * 1000)
        return f"{name}{labels_str} {value} {timestamp}"

    def get_output(self) -> str:
        """Get all metrics as Prometheus exposition format"""
        return "\n".join(self.metrics)

    def clear(self):
        """Clear all metrics"""
        self.metrics.clear()

# [PRODUCTION]: Add remote write, compression, batching
