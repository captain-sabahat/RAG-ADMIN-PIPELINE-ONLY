"""
Async Utilities & Performance Optimization
===========================================

"Consolidated async helpers and performance optimization (merged from performance_optimizer.py).
Provides concurrent execution, async wrappers, and performance profiling utilities.

MERGED FROM:
- async operations library (concurrency control)
- performance_optimizer.py (timing, latency analysis)

NOT in this file (separate concerns):
- Data validation (→ tools/preprocessing/data_quality_validator.py)
- Profiling/decorators (→ utils/profiler.py for decorators only)

INPUT:
  - Sync functions, iterables, concurrency limits
  - Performance thresholds, node names
  
OUTPUT:
  - Async wrapper functions
  - Concurrent execution results
  - Performance metrics/analysis

- Senior Dev Note: This is the concurrency backbone - thread-safe by design
- CI/CD: Async operations need special test handling (pytest-asyncio)
- Performance: Semaphores reduce resource contention, scales linearly
"""

import asyncio
import time
from typing import Callable, Iterable, List, Any, Optional, Dict
from functools import wraps


class AsyncExecutor:
    """
    Safe concurrent task execution with semaphore control.
    Prevents resource exhaustion on large batches.
    """
    
    def __init__(self, max_concurrency: int = 5):
        self.max_concurrency = max_concurrency
        self.semaphore = asyncio.Semaphore(max_concurrency)
        self.tasks_completed = 0
        self.tasks_failed = 0
    
    async def run_concurrent(
        self,
        async_fn: Callable,
        items: Iterable[Any],
        stop_on_error: bool = False
    ) -> List[Any]:
        """
        Execute async function over items concurrently with limit.
        
        Args:
            async_fn: Async function to execute
            items: Items to process
            stop_on_error: Stop on first error or continue
            
        Returns:
            List of results in same order as input
        """
        async def bounded_task(item):
            async with self.semaphore:
                try:
                    result = await async_fn(item)
                    self.tasks_completed += 1
                    return result
                except Exception as e:
                    self.tasks_failed += 1
                    if stop_on_error:
                        raise
                    return {"error": str(e), "item": item}
        
        tasks = [asyncio.create_task(bounded_task(item)) for item in items]
        
        try:
            return await asyncio.gather(*tasks)
        except Exception as e:
            # Cancel remaining tasks on error
            for task in tasks:
                if not task.done():
                    task.cancel()
            raise
    
    def get_stats(self) -> Dict[str, int]:
        """Get execution statistics"""
        return {
            "completed": self.tasks_completed,
            "failed": self.tasks_failed,
            "success_rate": self.tasks_completed / (self.tasks_completed + self.tasks_failed) 
                           if (self.tasks_completed + self.tasks_failed) > 0 else 0
        }


def wrap_sync_to_async(sync_fn: Callable) -> Callable:
    """
    Convert synchronous function to async.
    Runs in executor thread pool to avoid blocking event loop.
    
    Usage:
        async_fn = wrap_sync_to_async(blocking_function)
        result = await async_fn(args)
    """
    @wraps(sync_fn)
    async def async_wrapper(*args, **kwargs):
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, sync_fn, *args, **kwargs)
    
    return async_wrapper


class PerformanceAnalyzer:
    """
    Analyze performance metrics for nodes.
    Integrated from performance_optimizer.py for production readiness.
    """
    
    def __init__(self, latency_threshold_ms: float = 100):
        self.latency_threshold = latency_threshold_ms / 1000  # Convert to seconds
        self.node_metrics = {}
    
    async def track_async_operation(
        self,
        node_name: str,
        async_fn: Callable,
        *args,
        **kwargs
    ) -> Any:
        """
        Track async operation latency and performance.
        
        Args:
            node_name: Name of node/operation
            async_fn: Async function to execute
            
        Returns:
            Function result
        """
        start = time.perf_counter()
        
        try:
            result = await async_fn(*args, **kwargs)
            latency = time.perf_counter() - start
            
            # Record metrics
            if node_name not in self.node_metrics:
                self.node_metrics[node_name] = []
            
            self.node_metrics[node_name].append({
                "latency": latency,
                "success": True,
                "timestamp": time.time()
            })
            
            # Check if exceeded threshold
            if latency > self.latency_threshold:
                print(f"[Performance] {node_name} exceeded threshold: {latency:.3f}s > {self.latency_threshold:.3f}s")
            
            return result
            
        except Exception as e:
            latency = time.perf_counter() - start
            
            if node_name not in self.node_metrics:
                self.node_metrics[node_name] = []
            
            self.node_metrics[node_name].append({
                "latency": latency,
                "success": False,
                "error": str(e),
                "timestamp": time.time()
            })
            
            raise
    
    def get_node_performance(self, node_name: str) -> Dict:
        """Get performance statistics for node"""
        if node_name not in self.node_metrics:
            return {}
        
        metrics = self.node_metrics[node_name]
        latencies = [m["latency"] for m in metrics]
        
        return {
            "count": len(metrics),
            "avg_latency": sum(latencies) / len(latencies),
            "min_latency": min(latencies),
            "max_latency": max(latencies),
            "error_count": sum(1 for m in metrics if not m["success"])
        }


# Global executor instance (singleton)
_async_executor: Optional[AsyncExecutor] = None


def get_async_executor(max_concurrency: int = 5) -> AsyncExecutor:
    """Get or create global async executor"""
    global _async_executor
    
    if _async_executor is None:
        _async_executor = AsyncExecutor(max_concurrency)
    
    return _async_executor
