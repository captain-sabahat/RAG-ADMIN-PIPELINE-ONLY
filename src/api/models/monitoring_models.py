# Monitoring data models

"""
"Monitoring Models

Pydantic schemas for metrics, health, and resource telemetry.
Optimized for vectorized returns for dashboard efficiency, ready for rapid
expansion for new metric categories.
CI/CD: Changing field names/shape triggers Prometheus/Grafana integration snapshot tests."

- Senior Dev Note: Model must be expandable without breaking API versioning.
"""

from pydantic import BaseModel, Field
from typing import Dict, Optional, List

class Metric(BaseModel):
    name: str
    value: float
    labels: Optional[Dict[str, str]]

class NodeHealth(BaseModel):
    node: str
    status: str
    error_count: int
    avg_latency_ms: float
    max_latency_ms: float
    disabled: bool = False

class MonitoringStatusResponse(BaseModel):
    metrics: List[Metric]
    nodes: List[NodeHealth]
    summary: Dict[str, float]

class LatencyReport(BaseModel):
    node: str
    percentiles: Dict[str, float]

class ResourceReport(BaseModel):
    cpu_percent: float
    memory_percent: float
    disk_io: Optional[Dict[str, float]] = None
