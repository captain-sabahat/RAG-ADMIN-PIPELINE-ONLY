# Request performance tracking

"""
Performance Monitoring Middleware
=================================

"Real-time performance monitoring with latency-aware circuit breaking and
resource usage tracking. Implements auto-disable monitoring when performance
degrades to prevent cascading slowdowns in production systems."

- Senior Dev Note: This is your performance canary - it kills itself before killing your app
- CI/CD: Performance metrics feed SLA dashboards and auto-scaling decisions
- Production: Auto-tunes monitoring overhead based on system load
"""

import time
import psutil
import asyncio
from typing import Dict, Any, Optional
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from core.config_loader import load_monitoring_config
from core.logger import get_logger
from utils.profiler import async_profile_time

logger = get_logger(__name__)

class PerformanceMonitoringMiddleware(BaseHTTPMiddleware):
    """
    Performance monitoring with latency-aware auto-disable functionality.
    Protects system performance by reducing monitoring overhead when needed.
    """
    
    def __init__(self, app, environment: str = "development"):
        super().__init__(app)
        self.environment = environment
        self.config = load_monitoring_config()
        
        # Performance thresholds
        self.latency_threshold_ms = self.config.get("performance", {}).get("latency_threshold_ms", 100)
        self.cpu_threshold_percent = self.config.get("performance", {}).get("cpu_threshold_percent", 80)
        self.memory_threshold_percent = self.config.get("performance", {}).get("memory_threshold_percent", 85)
        
        # Monitoring state
        self.monitoring_enabled = True
        self.performance_history = []
        self.max_history_size = 100
        self.auto_disable_count = 0
        
        # Resource monitoring
        self.process = psutil.Process()
        self.last_resource_check = 0
        self.resource_check_interval = 5  # seconds
        
        logger.info(f"[Performance] Initialized - Latency threshold: {self.latency_threshold_ms}ms, "
                   f"CPU threshold: {self.cpu_threshold_percent}%, Memory threshold: {self.memory_threshold_percent}%")
    
    async def dispatch(self, request: Request, call_next):
        """
        Main performance monitoring dispatch with auto-disable logic.
        
        Performance: Self-monitors and disables when causing slowdown
        """
        if not self.monitoring_enabled:
            # Fast path: monitoring disabled, minimal overhead
            return await call_next(request)
        
        start_time = time.perf_counter()
        
        # Check system resources periodically
        await self._check_system_resources()
        
        # Monitor request processing
        try:
            response = await call_next(request)
            processing_time = time.perf_counter() - start_time
            
            # Record performance metrics
            await self._record_performance(request, response, processing_time, success=True)
            
            # Check if monitoring should be disabled
            await self._check_auto_disable(processing_time)
            
            # Add performance headers
            response.headers["X-Processing-Time"] = f"{processing_time:.3f}s"
            response.headers["X-Monitoring-Enabled"] = str(self.monitoring_enabled)
            
            return response
            
        except Exception as exc:
            processing_time = time.perf_counter() - start_time
            
            # Record error performance
            await self._record_performance(request, None, processing_time, success=False, error=exc)
            
            # Check auto-disable even for errors
            await self._check_auto_disable(processing_time)
            
            raise
    
    async def _check_system_resources(self):
        """
        Check system resources and disable monitoring if thresholds exceeded.
        Only checks periodically to avoid overhead.
        """
        current_time = time.time()
        if current_time - self.last_resource_check < self.resource_check_interval:
            return
        
        self.last_resource_check = current_time
        
        try:
            # Check CPU usage
            cpu_percent = self.process.cpu_percent(interval=0.1)
            
            # Check memory usage
            memory_info = self.process.memory_info()
            memory_percent = self.process.memory_percent()
            
            # Auto-disable if thresholds exceeded
            if cpu_percent > self.cpu_threshold_percent:
                await self._auto_disable_monitoring(f"CPU usage too high: {cpu_percent:.1f}%")
            elif memory_percent > self.memory_threshold_percent:
                await self._auto_disable_monitoring(f"Memory usage too high: {memory_percent:.1f}%")
            
            # Log resource usage in development
            if self.environment == "development":
                logger.debug(f"[Performance] CPU: {cpu_percent:.1f}%, Memory: {memory_percent:.1f}%")
            
        except Exception as e:
            logger.warning(f"[Performance] Resource check failed: {e}")
    
    async def _record_performance(self, request: Request, response: Optional[Response], 
                                processing_time: float, success: bool, error: Exception = None):
        """
        Record performance metrics for analysis.
        Maintains sliding window of recent performance data.
        """
        performance_record = {
            "timestamp": time.time(),
            "path": request.url.path,
            "method": request.method,
            "processing_time": processing_time,
            "success": success,
            "status_code": response.status_code if response else None,
            "error_type": type(error).__name__ if error else None
        }
        
        # Add to history (sliding window)
        self.performance_history.append(performance_record)
        if len(self.performance_history) > self.max_history_size:
            self.performance_history.pop(0)
        
        # Log slow requests
        if processing_time > (self.latency_threshold_ms / 1000):
            logger.warning(f"[Performance] Slow request: {request.method} {request.url.path} "
                         f"took {processing_time:.3f}s")
    
    async def _check_auto_disable(self, processing_time: float):
        """
        Check if monitoring should be auto-disabled due to performance impact.
        
        Args:
            processing_time: Current request processing time in seconds
        """
        # Convert threshold to seconds
        threshold_seconds = self.latency_threshold_ms / 1000
        
        if processing_time > threshold_seconds:
            # Check if this is a pattern (multiple slow requests)
            recent_slow_requests = [
                r for r in self.performance_history[-10:]  # Last 10 requests
                if r["processing_time"] > threshold_seconds
            ]
            
            # Auto-disable if >50% of recent requests are slow
            if len(recent_slow_requests) >= 5:
                await self._auto_disable_monitoring(
                    f"Consistent high latency: {len(recent_slow_requests)}/10 requests > {self.latency_threshold_ms}ms"
                )
    
    async def _auto_disable_monitoring(self, reason: str):
        """
        Auto-disable monitoring to protect system performance.
        
        Args:
            reason: Reason for disabling monitoring
        """
        if self.monitoring_enabled:
            self.monitoring_enabled = False
            self.auto_disable_count += 1
            
            logger.warning(f"[Performance] Auto-disabled monitoring: {reason}")
            
            # Schedule re-enable check (don't await to avoid blocking)
            asyncio.create_task(self._schedule_re_enable())
    
    async def _schedule_re_enable(self):
        """
        Schedule monitoring re-enable after cooldown period.
        Uses exponential backoff for repeated disables.
        """
        # Exponential backoff: 30s, 60s, 120s, 240s, max 300s
        cooldown_seconds = min(30 * (2 ** (self.auto_disable_count - 1)), 300)
        
        logger.info(f"[Performance] Monitoring will re-enable in {cooldown_seconds}s")
        
        await asyncio.sleep(cooldown_seconds)
        
        # Re-enable monitoring
        self.monitoring_enabled = True
        logger.info("[Performance] Monitoring re-enabled after cooldown")
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """
        Get current performance summary for admin dashboard.
        
        Returns:
            Performance metrics and status
        """
        if not self.performance_history:
            return {"status": "no_data"}
        
        # Calculate metrics from history
        total_requests = len(self.performance_history)
        successful_requests = sum(1 for r in self.performance_history if r["success"])
        failed_requests = total_requests - successful_requests
        
        processing_times = [r["processing_time"] for r in self.performance_history]
        avg_processing_time = sum(processing_times) / len(processing_times)
        max_processing_time = max(processing_times)
        min_processing_time = min(processing_times)
        
        # Calculate percentiles
        sorted_times = sorted(processing_times)
        p50_index = int(len(sorted_times) * 0.5)
        p95_index = int(len(sorted_times) * 0.95)
        p99_index = int(len(sorted_times) * 0.99)
        
        return {
            "status": "enabled" if self.monitoring_enabled else "disabled",
            "auto_disable_count": self.auto_disable_count,
            "total_requests": total_requests,
            "successful_requests": successful_requests,
            "failed_requests": failed_requests,
            "success_rate": successful_requests / total_requests if total_requests > 0 else 0,
            "processing_time": {
                "avg": avg_processing_time,
                "min": min_processing_time,
                "max": max_processing_time,
                "p50": sorted_times[p50_index] if p50_index < len(sorted_times) else 0,
                "p95": sorted_times[p95_index] if p95_index < len(sorted_times) else 0,
                "p99": sorted_times[p99_index] if p99_index < len(sorted_times) else 0,
            },
            "thresholds": {
                "latency_ms": self.latency_threshold_ms,
                "cpu_percent": self.cpu_threshold_percent,
                "memory_percent": self.memory_threshold_percent
            }
        }
    
    def force_enable_monitoring(self):
        """
        Force enable monitoring (admin override).
        Resets auto-disable count.
        """
        self.monitoring_enabled = True
        self.auto_disable_count = 0
        logger.info("[Performance] Monitoring force-enabled by admin")
    
    def force_disable_monitoring(self):
        """
        Force disable monitoring (admin override).
        """
        self.monitoring_enabled = False
        logger.info("[Performance] Monitoring force-disabled by admin")
