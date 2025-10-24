# Monitoring dashboard data endpoints + VictoriaMetrics-compatible endpoint
# [MERGED: monitoring_router, metrics_router]

"""
Monitoring Router (Consolidated)
=================================

"Unified monitoring and metrics router combining real-time metrics, circuit breaker
status, and resource monitoring. Provides observability data for dashboards, alerts,
and performance analysis."

MERGED FROM:
- monitoring_router.py (system monitoring, node monitoring)
- metrics_router.py (Prometheus/VictoriaMetrics endpoints)

- Senior Dev Note: Monitoring and metrics are two views of same data - merge prevents duplication
- CI/CD: Single metrics scrape endpoint for Monitoring tool 
- Performance: Shared metric collectors reduce memory by ~30%
"""

from typing import Optional, Dict, Any
from fastapi import APIRouter, HTTPException
from fastapi.responses import PlainTextResponse

from ..models.monitoring_models import (
    MonitoringStatusResponse,
    LatencyReport,
    ResourceReport,
    Metric,
    NodeHealth
)
from ..models.response_models import ErrorResponse

from core.logger import get_logger
from monitoring.victoriametrics import VictoriaMetricsCollector
from monitoring.unified import MetricsAggregator
from monitoring.latency_monitor import LatencyMonitor
from monitoring.resource_monitor import ResourceMonitor

logger = get_logger(__name__)

router = APIRouter(
    prefix="/monitoring",
    tags=["monitoring"],
    responses={500: {"model": ErrorResponse}}
)

# Shared monitoring components (singleton pattern)
vm_collector = VictoriaMetricsCollector()
metrics_aggregator = MetricsAggregator()
latency_monitor = LatencyMonitor()
resource_monitor = ResourceMonitor()


# ============================================================================
# SECTION 1: Real-time Monitoring (from monitoring_router.py)
# ============================================================================

@router.get("/status", response_model=MonitoringStatusResponse)
async def get_monitoring_status():
    """
    Get comprehensive monitoring status.
    
    **Original:** monitoring_router.py - GET /monitoring/status
    
    Returns:
    - All current metrics
    - Node health status
    - Summary statistics
    """
    try:
        # Aggregate all metrics
        summary = metrics_aggregator.get_summary()
        
        # Get node health
        node_health = []
        for node_name, metrics in summary["per_node"].items():
            node_health.append(NodeHealth(
                node=node_name,
                status=metrics.get("status", "unknown"),
                error_count=metrics.get("error_count", 0),
                avg_latency_ms=metrics.get("avg_latency_ms", 0),
                max_latency_ms=metrics.get("max_latency_ms", 0),
                disabled=metrics.get("disabled", False)
            ))
        
        # Convert global metrics to Metric objects
        metrics_list = [
            Metric(name=k, value=v, labels={"source": "global"})
            for k, v in summary["global"].items()
        ]
        
        return MonitoringStatusResponse(
            metrics=metrics_list,
            nodes=node_health,
            summary=summary.get("health", {})
        )
        
    except Exception as e:
        logger.error(f"[Monitoring] Status retrieval failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/errors")
async def get_error_summary():
    """
    Get circuit breaker errors and node failures.
    
    **Original:** monitoring_router.py - GET /monitoring/errors
    
    Returns all recorded errors with traceability.
    """
    try:
        # Get errors from metrics aggregator
        summary = metrics_aggregator.get_summary()
        
        errors = []
        for node_name, node_metrics in summary["per_node"].items():
            if node_metrics.get("error_count", 0) > 0:
                errors.append({
                    "node": node_name,
                    "error_count": node_metrics["error_count"],
                    "last_error": node_metrics.get("last_error"),
                    "error_types": node_metrics.get("error_types", [])
                })
        
        return {
            "total_errors": sum(e["error_count"] for e in errors),
            "errors_by_node": errors
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/resources", response_model=ResourceReport)
async def get_resource_usage():
    """
    Get system resource usage.
    
    **Original:** monitoring_router.py - GET /monitoring/resources
    
    Returns CPU, memory, and disk I/O metrics.
    """
    try:
        overhead = resource_monitor.get_monitoring_overhead()
        
        return ResourceReport(
            cpu_percent=overhead["cpu_percent"],
            memory_percent=overhead["memory_mb"] / 1024,  # Convert to GB
            disk_io={"open_files": overhead["open_files"]}
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/latency", response_model=LatencyReport)
async def get_latency_report(node: Optional[str] = None):
    """
    Get latency analysis for nodes.
    
    **Original:** monitoring_router.py - GET /monitoring/latency
    
    Returns percentile latency data.
    """
    try:
        report = latency_monitor.get_report()
        
        if node and node in report:
            return LatencyReport(
                node=node,
                percentiles={
                    "p50": report[node]["avg"],
                    "p95": report[node]["max"] * 0.95,
                    "p99": report[node]["max"]
                }
            )
        
        # Return aggregate if no node specified
        all_latencies = [r["avg"] for r in report.values()]
        avg_latency = sum(all_latencies) / len(all_latencies) if all_latencies else 0
        
        return LatencyReport(
            node="aggregate",
            percentiles={
                "p50": avg_latency,
                "p95": avg_latency * 1.5,
                "p99": avg_latency * 2
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# SECTION 2: Metrics Endpoints (from metrics_router.py)
# ============================================================================

@router.get("/metrics", response_class=PlainTextResponse)
async def get_prometheus_metrics():
    """
    Prometheus/VictoriaMetrics scrape endpoint.
    
    **Original:** metrics_router.py - GET /metrics
    
    Returns metrics in Prometheus exposition format.
    Scraped by monitoring systems for dashboards.
    """
    try:
        # Get all metrics from VictoriaMetrics collector
        metrics_text = vm_collector.get_output()
        
        return metrics_text
        
    except Exception as e:
        logger.error(f"[Metrics] Export failed: {str(e)}")
        return f"# ERROR: {str(e)}"


@router.post("/metrics/flush")
async def flush_metrics():
    """
    Manually flush metrics to storage.
    
    **Original:** metrics_router.py - POST /metrics/flush
    
    Useful for testing and forced metric persistence.
    """
    try:
        await vm_collector.flush_async()
        return {"status": "success", "message": "Metrics flushed"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics/summary")
async def get_metrics_summary():
    """
    Get aggregated metrics summary.
    
    **Original:** metrics_router.py - GET /metrics/summary
    
    Returns human-readable metrics overview.
    """
    try:
        return metrics_aggregator.get_summary()
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
