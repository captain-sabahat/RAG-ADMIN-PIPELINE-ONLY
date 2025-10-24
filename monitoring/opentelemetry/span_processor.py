# Async span processing
"""
OpenTelemetry Span Processor - Custom Processing
-------------------------------------------------
Custom span processing with filtering and enrichment.
"""
from opentelemetry.sdk.trace import SpanProcessor
from opentelemetry.sdk.trace.export import SpanExporter
from typing import Optional

class CustomSpanProcessor(SpanProcessor):
    def __init__(self, exporter: SpanExporter, filter_fn = None):
        self.exporter = exporter
        self.filter_fn = filter_fn
        self.span_buffer = []

    def on_start(self, span, parent_context):
        """Called when span starts"""
        # Enrich span with custom attributes
        span.set_attribute("pipeline.version", "0.1.0")
        span.set_attribute("environment", "development")

    def on_end(self, span):
        """Called when span ends"""
        # Filter spans before export
        if self.filter_fn and not self.filter_fn(span):
            return  # Skip this span
        
        # Add to buffer
        self.span_buffer.append(span)
        
        # Export in batches
        if len(self.span_buffer) >= 100:
            self.flush()

    def flush(self):
        """Flush buffered spans to exporter"""
        if self.span_buffer:
            self.exporter.export(self.span_buffer)
            self.span_buffer.clear()

    def shutdown(self):
        """Shutdown processor"""
        self.flush()
        self.exporter.shutdown()

# [PRODUCTION]: Add sampling, error-only tracing, cost optimization
