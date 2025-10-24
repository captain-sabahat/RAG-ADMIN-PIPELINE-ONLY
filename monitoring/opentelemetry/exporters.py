# OTEL exporters (Jaeger, Zipkin)
"""
OpenTelemetry Exporters - Jaeger, Zipkin, OTLP
-----------------------------------------------
Configure trace exporters for distributed tracing.
"""
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter

class ExporterConfig:
    @staticmethod
    def get_jaeger_exporter(host: str = "localhost", port: int = 6831):
        """Get Jaeger exporter"""
        return JaegerExporter(
            agent_host_name=host,
            agent_port=port,
        )

    @staticmethod
    def get_otlp_exporter(endpoint: str = "http://localhost:4317"):
        """Get OTLP exporter for OpenTelemetry Collector"""
        return OTLPSpanExporter(endpoint=endpoint)

    @staticmethod
    def get_console_exporter():
        """Get console exporter for development"""
        return ConsoleSpanExporter()

    @staticmethod
    def create_batch_processor(exporter, max_queue_size: int = 2048):
        """Create batch span processor"""
        return BatchSpanProcessor(
            exporter,
            max_queue_size=max_queue_size,
            max_export_batch_size=512
        )

# [PRODUCTION]: Add custom exporters, compression, retry logic
