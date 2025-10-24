# Performance profiling utilities

"""
Profiler utility for timing, memory, and resource usage.

Purpose:
- Decorators + helpers for profiling both sync and async functions.
- No data validation logic here. Designed for pipeline, node, or tool performance insight.
"""

import time
import functools
import asyncio

def profile_time(sync_fn):
    """
    Decorator to time a synchronous function's wall time.
    """
    @functools.wraps(sync_fn)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = sync_fn(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"[Profiler] {sync_fn.__name__} took {elapsed:.3f}s")
        return result
    return wrapper

def async_profile_time(async_fn):
    """
    Decorator to time an async function's wall time.
    """
    @functools.wraps(async_fn)
    async def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = await async_fn(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"[Profiler] {async_fn.__name__} took {elapsed:.3f}s")
        return result
    return wrapper

async def async_execution_time_below(async_fn, threshold: float, *args, **kwargs) -> bool:
    """
    Run async_fn and return True if elapsed time < threshold seconds.
    """
    start = time.perf_counter()
    await async_fn(*args, **kwargs)
    elapsed = time.perf_counter() - start
    return elapsed < threshold
