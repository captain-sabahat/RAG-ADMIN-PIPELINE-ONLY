 # Lightweight middleware stack

"""
Middleware Package Initialization
=================================

"FastAPI middleware stack for production RAG pipeline. This module orchestrates 
auth, error handling, performance monitoring, and observability in a layered 
approach. Designed for zero-downtime deployments with circuit breaker patterns 
and async-first architecture."

- Senior Dev Note: Keep middleware order critical (auth → error → logging → tracing)
- CI/CD: Auto-registers all middleware through dependency injection
- Performance: Sub-millisecond overhead per request with conditional tracing
"""

from .auth_middleware import AdminAuthMiddleware
from .error_middleware import ErrorHandlingMiddleware
from .observability_middleware import ObservabilityMiddleware
from .mlflow_middleware import MLflowTrackingMiddleware
from .performance_middleware import PerformanceMonitoringMiddleware

__all__ = [
    "AdminAuthMiddleware",
    "ErrorHandlingMiddleware", 
    "ObservabilityMiddleware",
    "MLflowTrackingMiddleware",
    "PerformanceMonitoringMiddleware"
]

# Middleware registration order (CRITICAL - do not change)
MIDDLEWARE_STACK = [
    # 1. Auth first - fail fast for unauthorized requests
    ("auth", AdminAuthMiddleware),
    
    # 2. Error handling - catches all downstream errors
    ("error", ErrorHandlingMiddleware),
    
    # 3. Performance monitoring - tracks after auth/error resolved
    ("performance", PerformanceMonitoringMiddleware),
    
    # 4. Observability - logs and traces successful requests
    ("observability", ObservabilityMiddleware),
    
    # 5. MLflow last - only for successful pipeline operations
    ("mlflow", MLflowTrackingMiddleware),
]

def register_middleware(app, environment: str = "development"):
    """
    Register all middleware in correct order based on environment.
    
    Args:
        app: FastAPI application instance
        environment: Current environment (dev/test/prod)
    """
    for name, middleware_class in MIDDLEWARE_STACK:
        # Skip certain middleware in test environment for speed
        if environment == "test" and name in ["observability", "mlflow"]:
            continue
            
        app.add_middleware(middleware_class)
        print(f"[Middleware] Registered: {name}")
