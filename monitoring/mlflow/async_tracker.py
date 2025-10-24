# Async MLflow logging wrapper
"""
Async MLflow tracker with minimal overhead
"""
import asyncio
import mlflow
from typing import Dict, Any

class AsyncMLflowTracker:
    def __init__(self, experiment_name: str = "rag-pipeline"):
        mlflow.set_experiment(experiment_name)
        mlflow.config.enable_async_logging()  # Global async mode
        self.run_id = None

    async def start_run_async(self, run_name: str):
        """Start MLflow run asynchronously"""
        await asyncio.to_thread(mlflow.start_run, run_name=run_name)
        self.run_id = mlflow.active_run().info.run_id

    async def log_metrics_async(self, metrics: Dict[str, float]):
        """Async metric logging (non-blocking)"""
        await asyncio.to_thread(mlflow.log_metrics, metrics, synchronous=False)

    async def log_params_async(self, params: Dict[str, Any]):
        """Async parameter logging"""
        await asyncio.to_thread(mlflow.log_params, params)

    async def end_run_async(self):
        """End MLflow run"""
        await asyncio.to_thread(mlflow.end_run)

# [PRODUCTION]: Add connection pooling, batch operations
