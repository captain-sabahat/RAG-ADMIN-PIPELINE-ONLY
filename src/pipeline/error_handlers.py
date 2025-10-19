"""
error_handlers.py
-----------------
Centralized error handling and recovery routines for pipeline nodes.
Tracks errors per node, includes directory/module flag for reporting.
Returns a detailed error object for use in logging, debugging, monitoring.

[DEPLOYMENT COMMENT]: Add granular error classes and recovery logic.
[MONITORING COMMENT]: Integrate with logging/alerting.
"""

import traceback
import os

class AdvancedCircuitBreaker:
    def __init__(self):
        self.failures = []   # List of all node failures

    def evaluate(self, node_name, node_instance, error):
        # Determine code directory/module from __file__ attribute if available
        node_module = getattr(node_instance, "__module__", str(type(node_instance)))
        node_dir = os.path.dirname(getattr(node_instance, '__module__', str(type(node_instance))))
        tb = traceback.format_exc()
        error_record = {
            "node": node_name,
            "directory": node_dir,
            "error_type": type(error).__name__,
            "error_msg": str(error),
            "traceback": tb
        }
        self.failures.append(error_record)
        print(f"[CIRCUIT BREAKER] Node `{node_name}` failed in `{node_dir}`: {type(error).__name__}: {error}")
        print(f"[TRACEBACK]\n{tb}")
        # [DEPLOYMENT]: Optionally trigger alerts/UI updates here

        # Raise exception with flag for higher-level orchestration
        raise RuntimeError(
            f"CircuitBreaker: `{node_name}` failed in `{node_dir}`\n"
            f"{type(error).__name__}: {error}\n"
            f"(See error_handlers.failures for details.)"
        )

# Usage in your PipelineGraph wrapper

def _node_wrapper(self, node_fn, node_name, node_instance):
    def wrapper(inputs):
        try:
            result = node_fn(inputs)
            self.metrics.report(node_name, "ok")
            return result
        except Exception as e:
            self.metrics.report(node_name, "break", error=e)
            self.circuit_breaker.evaluate(node_name, node_instance, e)  # <-- use AdvancedCircuitBreaker
    return wrapper

# In PipelineGraph:
self.circuit_breaker = AdvancedCircuitBreaker()
# And pass node_instance to each wrapper