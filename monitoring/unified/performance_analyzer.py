# Analyze monitoring overhead
"""
Unified Performance Analyzer - Cross-System Analysis
-----------------------------------------------------
Analyzes performance across all monitoring systems.
"""
import asyncio
from typing import Dict, List
import statistics

class PerformanceAnalyzer:
    def __init__(self):
        self.node_metrics = {}
        self.historical_data = []

    async def analyze_node_async(self, node_name: str, metrics: Dict) -> Dict:
        """Analyze performance metrics for a node"""
        analysis = {
            "node": node_name,
            "latency_p50": metrics.get("p50_latency_ms", 0),
            "latency_p95": metrics.get("p95_latency_ms", 0),
            "latency_p99": metrics.get("p99_latency_ms", 0),
            "error_rate": metrics.get("error_rate", 0),
            "throughput": metrics.get("throughput_per_sec", 0),
            "health_score": self._calculate_health_score(metrics)
        }
        
        self.node_metrics[node_name] = analysis
        return analysis

    def _calculate_health_score(self, metrics: Dict) -> float:
        """Calculate overall health score (0-100)"""
        score = 100.0
        
        # Penalize high latency
        if metrics.get("p95_latency_ms", 0) > 100:
            score -= 20
        
        # Penalize high error rate
        if metrics.get("error_rate", 0) > 0.01:
            score -= 30
        
        # Penalize low throughput
        if metrics.get("throughput_per_sec", 0) < 10:
            score -= 10
        
        return max(0, score)

    async def identify_bottlenecks_async(self) -> List[str]:
        """Identify performance bottlenecks"""
        bottlenecks = []
        
        for node_name, analysis in self.node_metrics.items():
            if analysis["latency_p95"] > 200:
                bottlenecks.append(f"{node_name}: High latency ({analysis['latency_p95']}ms)")
            
            if analysis["error_rate"] > 0.05:
                bottlenecks.append(f"{node_name}: High error rate ({analysis['error_rate']*100:.1f}%)")
            
            if analysis["health_score"] < 50:
                bottlenecks.append(f"{node_name}: Low health score ({analysis['health_score']:.1f})")
        
        return bottlenecks

    async def get_recommendations_async(self) -> List[str]:
        """Get performance optimization recommendations"""
        recommendations = []
        bottlenecks = await self.identify_bottlenecks_async()
        
        if bottlenecks:
            recommendations.append("Identified bottlenecks:")
            recommendations.extend([f"  - {b}" for b in bottlenecks])
        
        # Check if monitoring overhead is too high
        if self._is_monitoring_heavy():
            recommendations.append("Consider disabling tracing on slow nodes")
        
        return recommendations

    def _is_monitoring_heavy(self) -> bool:
        """Check if monitoring is causing overhead"""
        # [PRODUCTION]: Implement actual check
        return False

    def get_summary(self) -> Dict:
        """Get performance summary"""
        if not self.node_metrics:
            return {"error": "No metrics available"}
        
        all_latencies = [m["latency_p95"] for m in self.node_metrics.values()]
        all_scores = [m["health_score"] for m in self.node_metrics.values()]
        
        return {
            "avg_latency_p95": statistics.mean(all_latencies),
            "max_latency_p95": max(all_latencies),
            "avg_health_score": statistics.mean(all_scores),
            "nodes_analyzed": len(self.node_metrics),
            "healthy_nodes": sum(1 for s in all_scores if s >= 80)
        }

# [PRODUCTION]: Add trend analysis, predictive alerts, ML-based optimization
