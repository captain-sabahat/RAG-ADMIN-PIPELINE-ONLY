# MLflow overhead optimization
#|       # - Async logging enabled globally
#│       # - Selective logging per environment
#│       # - Batch metric logging
#│       # - Disable auto-logging (manual control)
"""
MLflow optimization utilities
"""
import mlflow

def optimize_mlflow():
    """Apply all MLflow optimizations"""
    # Enable async logging globally
    mlflow.config.enable_async_logging()
    
    # Disable auto-logging (manual control)
    mlflow.langchain.autolog(disable=True)
    
    # Set batch size for metrics
    mlflow.config.set_config("mlflow.tracking.log_metrics_batch_size", 100)
    
    print("[MLflow] Optimizations applied: async enabled, autolog disabled")

# [DEPLOYMENT]: Add custom metric aggregation, sampling config
