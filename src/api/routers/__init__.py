# API endpoint routers (async)

"""
Router Package Initialization
==============================

"Consolidated router registry for production RAG pipeline. Merged from 6 separate
routers down to 3 logical domains (pipeline, monitoring, admin) to reduce boilerplate
while maintaining clear separation of concerns. Each router handles related endpoints
with minimal cross-dependencies."

- Senior Dev Note: Router consolidation reduces FastAPI app.include_router calls by 50%
- CI/CD: Auto-discovery for OpenAPI generation, fewer files to track in deployment
- Architecture: Each router is self-contained and can be independently versioned
"""

from .pipeline import router as pipeline_router
from .monitoring import router as monitoring_router
from .admin import router as admin_router

__all__ = ["pipeline_router", "monitoring_router", "admin_router"]

# Router registration order for FastAPI app
# Usage in main.py:
#   from api.routers import pipeline_router, monitoring_router, admin_router
#   app.include_router(pipeline_router)
#   app.include_router(monitoring_router)
#   app.include_router(admin_router)
