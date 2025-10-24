# FastAPI application (async-first)

"""
FastAPI API Package Initialization
===================================

"Entry point for all API module imports and configuration.
Centralizes router registration, middleware setup, and app lifecycle management.
Designed for clean separation between app bootstrap (main.py) and API layer setup."

- Senior Dev Note: This file should be thin - defer heavy logic to main.py
- CI/CD: Changes here affect all API tests and startup sequence
- Performance: Import only what's needed; lazy-load large dependencies in main.py
"""

# Avoid circular imports: only import core structures, not full implementations
from .routers import pipeline_router, monitoring_router, admin_router
from .middleware import (
    AdminAuthMiddleware,
    ErrorHandlingMiddleware,
    ObservabilityMiddleware,
    MLflowTrackingMiddleware,
    PerformanceMonitoringMiddleware
)

__all__ = [
    # Routers
    "pipeline_router",
    "monitoring_router", 
    "admin_router",
    
    # Middleware
    "AdminAuthMiddleware",
    "ErrorHandlingMiddleware",
    "ObservabilityMiddleware",
    "MLflowTrackingMiddleware",
    "PerformanceMonitoringMiddleware"
]

# Version string for API
API_VERSION = "0.1.0"
