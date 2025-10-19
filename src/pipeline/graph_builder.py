"""
graph_builder.py
----------------
Defines the LangGraph workflow for the pre-RAG ingestion pipeline with node orchestration.
Adds metrics for circuit-breaking and runtime node error tracking.

[DEPLOYMENT]: Refactor for async, real-time metrics, UI traces.
[PRODUCTION]: Integrate health checks, node swaps, advanced circuit breaker logic.
"""

from langgraph.graph import StateGraph, END
from .error_handlers import AdvancedCircuitBreaker
from .nodes.ingestion_node import IngestionNode
from .nodes.preprocessing_node import PreprocessingNode
from .nodes.chunking_node import ChunkingNode
from .nodes.embedding_node import EmbeddingNode
from .nodes.vectordb_upsert_node import VectorDbUpsertNode

class RuntimeMetrics:
    """Tracks node errors and runtime circuit breaker state."""
    def __init__(self):
        self.node_errors = {}
        self.node_status = {}

    def report(self, node_name, status, error=None):
        self.node_status[node_name] = status
        if error:
            self.node_errors.setdefault(node_name, []).append(str(error))

class PipelineGraph:
    def __init__(self, config):
        self.config = config
        self.metrics = RuntimeMetrics()  # Tracks runtime node health
        self.circuit_breaker = AdvancedCircuitBreaker()

        self.ingestion = IngestionNode(config['ingestion'])
        self.preprocessing = PreprocessingNode(config['preprocessing'])
        self.chunking = ChunkingNode(config['chunking'])
        self.embedding = EmbeddingNode(config['embeddings'])
        self.upsert = VectorDbUpsertNode(config['vectordb'])

        # LangGraph sequential orchestration
        self.graph = StateGraph()
        self.graph.add_node("ingest", self._node_wrapper(self.ingestion.run, "ingest"))
        self.graph.add_node("preprocess", self._node_wrapper(self.preprocessing.run, "preprocess"))
        self.graph.add_node("chunk", self._node_wrapper(self.chunking.run, "chunk"))
        self.graph.add_node("embed", self._node_wrapper(self.embedding.run, "embed"))
        self.graph.add_node("upsert", self._node_wrapper(self.upsert.run, "upsert"))
        self.graph.add_node(END)

        self.graph.add_edge("ingest", "preprocess")
        self.graph.add_edge("preprocess", "chunk")
        self.graph.add_edge("chunk", "embed")
        self.graph.add_edge("embed", "upsert")
        self.graph.add_edge("upsert", END)

        self.graph.set_entry_point("ingest")
        self.compiled_graph = self.graph.compile()

    def _node_wrapper(self, node_fn, node_name):
        def wrapper(inputs):
            try:
                result = node_fn(inputs)
                self.metrics.report(node_name, "ok")
                return result
            except Exception as e:
                self.metrics.report(node_name, "break", error=e)
                # **Advanced circuit breaker: records and raises rich node/directory fault**
                self.circuit_breaker.evaluate(node_name, node_instance, e)
        return wrapper

    def run(self, files):
        try:
            output = self.compiled_graph.invoke(files)
        except Exception as e:
            print(f"[PIPELINE] {str(e)}")  # [DEPLOYMENT]: Use logger and return code
            print(f"Circuit Breaker Failures: {self.circuit_breaker.failures}")
            # Surface failures as needed!
        print("Node Health:", self.metrics.node_status)
        print("Node Errors:", self.metrics.node_errors)
        return output

# [DEPLOYMENT]: Replace print metrics with structured logging and UI dashboard feed.
# [MONITORING]: Push metrics to Prometheus/Netdata in production.
