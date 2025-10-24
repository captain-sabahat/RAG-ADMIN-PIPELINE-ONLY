"""
Monitoring Module - Cost-Optimized Observability Stack
-------------------------------------------------------
Replaces expensive SaaS tools with open-source alternatives:
- VictoriaMetrics replaces Prometheus (10x compression)
- Netdata replaces Grafana Cloud ($49/month → $0)
- Langfuse replaces LangSmith ($39/month → $0)
- Selective MLflow (2-5% CPU overhead vs 10-20%)
- Conditional OpenTelemetry (10% sampling)

All with latency-aware auto-disable and circuit breaker integration.
"""

from .langfuse import LangfuseTracer, TokenCounter
from .mlflow import AsyncMLflowTracker, SelectiveLogger, optimize_mlflow
from .netdata import configure_netdata_agent, NetdataHealthChecker
from .opentelemetry import ConditionalTracer, SamplingConfig
from .victoriametrics import VictoriaMetricsCollector, VictoriaMetricsClient
from .unified import DashboardAggregator, MetricsAggregator, AlertManager
from .circuit_breaker import AdvancedCircuitBreaker
from .latency_monitor import LatencyMonitor
from .health_checker import HealthChecker
from .resource_monitor import ResourceMonitor

__all__ = [
    # Langfuse (LangSmith replacement)
    "LangfuseTracer",
    "TokenCounter",
    
    # MLflow (optimized)
    "AsyncMLflowTracker",
    "SelectiveLogger",
    "optimize_mlflow",
    
    # Netdata (Grafana replacement)
    "configure_netdata_agent",
    "NetdataHealthChecker",
    
    # OpenTelemetry (conditional)
    "ConditionalTracer",
    "SamplingConfig",
    
    # VictoriaMetrics (Prometheus replacement)
    "VictoriaMetricsCollector",
    "VictoriaMetricsClient",
    
    # Unified monitoring
    "DashboardAggregator",
    "MetricsAggregator",
    "AlertManager",
    
    # Core monitoring utilities
    "AdvancedCircuitBreaker",
    "LatencyMonitor",
    "HealthChecker",
    "ResourceMonitor",
]

# [PRODUCTION]: Add monitoring initialization logic, config validation
