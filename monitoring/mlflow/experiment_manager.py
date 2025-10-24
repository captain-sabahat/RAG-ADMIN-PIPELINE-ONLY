# Experiment lifecycle management
"""
MLflow Experiment Manager - Lifecycle Management
-------------------------------------------------
Manages MLflow experiments with proper lifecycle.
"""
import asyncio
import mlflow
from typing import Dict, List, Optional

class ExperimentManager:
    def __init__(self):
        self.active_experiments = {}

    async def create_experiment_async(self, name: str, tags: Dict = None) -> str:
        """Create new experiment asynchronously"""
        experiment_id = await asyncio.to_thread(
            mlflow.create_experiment,
            name,
            tags=tags or {}
        )
        self.active_experiments[name] = experiment_id
        print(f"[MLflow] Created experiment '{name}': {experiment_id}")
        return experiment_id

    async def set_experiment_async(self, name: str):
        """Set active experiment"""
        await asyncio.to_thread(mlflow.set_experiment, name)
        print(f"[MLflow] Set active experiment: {name}")

    async def search_runs_async(self, experiment_id: str, filter_string: str = "") -> List:
        """Search runs in experiment"""
        runs = await asyncio.to_thread(
            mlflow.search_runs,
            experiment_ids=[experiment_id],
            filter_string=filter_string
        )
        return runs

    async def get_best_run_async(self, experiment_id: str, metric_name: str) -> Optional[Dict]:
        """Get best run based on metric"""
        runs = await self.search_runs_async(experiment_id)
        if runs.empty:
            return None
        
        best_run = runs.loc[runs[f"metrics.{metric_name}"].idxmax()]
        return best_run.to_dict()

    async def delete_experiment_async(self, experiment_id: str):
        """Delete experiment"""
        await asyncio.to_thread(mlflow.delete_experiment, experiment_id)
        print(f"[MLflow] Deleted experiment: {experiment_id}")

    def list_experiments(self) -> List[str]:
        """List all experiment names"""
        return list(self.active_experiments.keys())

# [PRODUCTION]: Add experiment comparison, auto-cleanup of old runs
