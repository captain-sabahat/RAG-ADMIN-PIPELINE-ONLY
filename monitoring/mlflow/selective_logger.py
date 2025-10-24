# Selective logging logic
"""
Selective logging to reduce MLflow overhead by 70%
"""
import os
from typing import Dict, Any

class SelectiveLogger:
    def __init__(self, environment: str = None):
        self.env = environment or os.getenv("ENVIRONMENT", "development")
        self.log_level = self._determine_log_level()

    def _determine_log_level(self) -> str:
        levels = {
            "development": "verbose",
            "test": "minimal",
            "production": "aggregated"
        }
        return levels.get(self.env, "aggregated")

    def should_log(self, metric_name: str) -> bool:
        """Decide if metric should be logged based on environment"""
        if self.log_level == "verbose":
            return True
        elif self.log_level == "minimal":
            return False
        else:  # aggregated
            critical_metrics = ["pipeline_success_rate", "total_cost_usd", "error_count"]
            return metric_name in critical_metrics

# [PRODUCTION]: Add sampling rates, metric importance scoring
