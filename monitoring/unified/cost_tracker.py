# Monitor monitoring costs
"""
Unified Cost Tracker - Monitor All Monitoring Costs
----------------------------------------------------
Tracks cost of monitoring systems themselves.
"""
import asyncio
from typing import Dict
from datetime import datetime

class CostTracker:
    def __init__(self):
        self.costs = {
            "victoria_metrics": 0.0,
            "netdata": 0.0,
            "langfuse": 0.0,
            "mlflow": 0.0,
            "opentelemetry": 0.0
        }
        self.monthly_budget = 20.0  # $20/month target

    async def track_embedding_cost_async(self, tokens: int, cost_per_1k: float):
        """Track embedding API costs"""
        cost = (tokens / 1000) * cost_per_1k
        self.costs["embedding_api"] = self.costs.get("embedding_api", 0.0) + cost

    async def track_compute_cost_async(self, cpu_hours: float, cost_per_hour: float):
        """Track compute costs"""
        cost = cpu_hours * cost_per_hour
        self.costs["compute"] = self.costs.get("compute", 0.0) + cost

    def get_total_cost(self) -> float:
        """Get total monitoring cost"""
        return sum(self.costs.values())

    def get_breakdown(self) -> Dict:
        """Get cost breakdown"""
        total = self.get_total_cost()
        breakdown = {
            "total_usd": total,
            "monthly_budget": self.monthly_budget,
            "budget_remaining": self.monthly_budget - total,
            "breakdown": self.costs,
            "savings": {
                "vs_grafana_cloud": 49.0,
                "vs_langsmith": 39.0,
                "vs_aws_prometheus": 9.0,
                "total_saved": 97.0
            }
        }
        return breakdown

    def is_over_budget(self) -> bool:
        """Check if over budget"""
        return self.get_total_cost() > self.monthly_budget

    def get_report(self) -> str:
        """Generate cost report"""
        breakdown = self.get_breakdown()
        report = f"""
=== Monitoring Cost Report ===
Date: {datetime.now().isoformat()}

Total Cost: ${breakdown['total_usd']:.2f}
Monthly Budget: ${breakdown['monthly_budget']:.2f}
Remaining: ${breakdown['budget_remaining']:.2f}

Breakdown:
{chr(10).join(f"  - {k}: ${v:.2f}" for k, v in breakdown['breakdown'].items())}

Total Saved vs SaaS: ${breakdown['savings']['total_saved']:.2f}/month
"""
        return report

# [PRODUCTION]: Add alerting on budget exceed, forecasting
