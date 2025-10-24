# OpenTelemetry (conditional)
"""
OpenTelemetry - Conditional Tracing (10% sampling)
---------------------------------------------------
Latency-aware distributed tracing.
"""
from .conditional_tracer import ConditionalTracer
from .sampling_config import SamplingConfig

__all__ = ["ConditionalTracer", "SamplingConfig"]
