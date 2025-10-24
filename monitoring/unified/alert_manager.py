# Centralized alerting
"""
Centralized alerting system
"""
from typing import List, Dict, Callable

class AlertManager:
    def __init__(self):
        self.alerts = []
        self.handlers: List[Callable] = []

    def register_handler(self, handler: Callable):
        """Register alert handler (e.g., email, Slack, PagerDuty)"""
        self.handlers.append(handler)

    async def check_and_alert(self, metrics: Dict):
        """Check metrics against thresholds and fire alerts"""
        alerts = []
        
        # Error rate threshold
        if metrics.get("error_rate", 0) > 0.05:
            alerts.append({"level": "critical", "msg": "High error rate detected"})
        
        # Latency threshold
        if metrics.get("p95_latency_ms", 0) > 1000:
            alerts.append({"level": "warning", "msg": "High latency detected"})
        
        # Circuit breaker
        if metrics.get("circuit_breaker_failures", 0) > 0:
            alerts.append({"level": "critical", "msg": "Circuit breaker activated"})
        
        # Trigger all handlers
        for alert in alerts:
            for handler in self.handlers:
                await self._call_handler(handler, alert)

    async def _call_handler(self, handler: Callable, alert: Dict):
        try:
            await handler(alert)
        except Exception as e:
            print(f"[AlertManager] Handler failed: {e}")

# [PRODUCTION]: Add Slack/email/PagerDuty integrations
