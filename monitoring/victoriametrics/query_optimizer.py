# Optimized MetricsQL queries
"""
Optimized MetricsQL queries for VictoriaMetrics
"""
class QueryOptimizer:
    @staticmethod
    def get_node_health_query() -> str:
        """Get node health status"""
        return """
        avg_over_time(node_status{job="rag-pipeline"}[5m])
        """

    @staticmethod
    def get_latency_query(node_name: str) -> str:
        """Get node latency metrics"""
        return f"""
        histogram_quantile(0.95, 
            rate(node_latency_ms{{node="{node_name}"}}[5m])
        )
        """

    @staticmethod
    def get_error_rate_query(node_name: str) -> str:
        """Get error rate for node"""
        return f"""
        rate(node_errors{{node="{node_name}"}}[5m])
        """

# [PRODUCTION]: Add more complex aggregations, alert queries
