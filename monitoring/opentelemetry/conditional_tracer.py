# Conditional tracing logic (10% sampling)
"""
Conditional OTEL tracing with sampling
"""
import random
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.sampling import TraceIdRatioBased

class ConditionalTracer:
    def __init__(self, sample_rate: float = 0.1, enabled_nodes: list = None):
        self.sample_rate = sample_rate
        self.enabled_nodes = enabled_nodes or []
        self.tracer = self._setup_tracer()

    def _setup_tracer(self):
        """Setup tracer with sampling"""
        sampler = TraceIdRatioBased(self.sample_rate)
        provider = TracerProvider(sampler=sampler)
        trace.set_tracer_provider(provider)
        return trace.get_tracer(__name__)

    def should_trace(self, node_name: str) -> bool:
        """Decide if this node should be traced"""
        if node_name not in self.enabled_nodes:
            return False
        return random.random() < self.sample_rate

    def trace_span(self, operation: str):
        """Create trace span if sampling allows"""
        return self.tracer.start_as_current_span(operation)

# [PRODUCTION]: Add error-based sampling (always trace errors)
