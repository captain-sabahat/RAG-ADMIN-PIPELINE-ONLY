"""
main.py >>> FastAPI app with async lifespan

FastAPI Application Entrypoint
===============================

"Main application factory and lifecycle management.
Configures FastAPI app with routers, middleware, lifespan events, and CORS.
Designed as lightweight orchestrator delegating to submodules."

LIFECYCLE:
1. Load environment and config
2. Initialize FastAPI app
3. Register middleware in correct order
4. Register routers
5. Setup lifespan events (startup/shutdown)
6. Return configured app for uvicorn

- Senior Dev Note: Keep this file as orchestrator only - move logic to dependencies/routers
- CI/CD: This file controls startup order - changes here affect all deployments
- Performance: Middleware order is critical (auth → error → monitoring → business logic)
"""

import os
import asyncio
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from core.config_loader import get_config_loader, load_secrets
from core.logger import get_logger

from api import (
    pipeline_router,
    monitoring_router,
    admin_router,
    API_VERSION
)
from api.middleware import (
    AdminAuthMiddleware,
    ErrorHandlingMiddleware,
    PerformanceMonitoringMiddleware,
    ObservabilityMiddleware,
    MLflowTrackingMiddleware
)

logger = get_logger(__name__)


# ============================================================================
# SECTION 1: Application Factory
# ============================================================================

def create_app(environment: Optional[str] = None) -> FastAPI:
    """
    Create and configure FastAPI application.
    
    Args:
        environment: Override environment (dev/test/prod), defaults to env var
        
    Returns:
        Configured FastAPI application
    """
    # Determine environment
    env = environment or os.getenv("ENVIRONMENT", "development")
    
    # Load configuration
    config_loader = get_config_loader()
    pipeline_config = config_loader.load_pipeline_config()
    monitoring_config = config_loader.load_monitoring_config()
    secrets = load_secrets()
    
    logger.info(f"[App] Initializing RAG pipeline API - Environment: {env}, Version: {API_VERSION}")
    
    # Create FastAPI app with lifespan context manager
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        """Handle app startup and shutdown events"""
        # STARTUP
        await _on_startup(app, env)
        yield
        # SHUTDOWN
        await _on_shutdown(app, env)
    
    # Create app instance
    app = FastAPI(
        title="RAG Admin Pipeline API",
        description="Production-ready RAG ingestion and admin pipeline",
        version=API_VERSION,
        lifespan=lifespan,
        debug=(env == "development")
    )
    
    # ========================================================================
    # SECTION 2: CORS Configuration
    # ========================================================================
    
    cors_origins = _get_cors_origins(env)
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    logger.info(f"[App] CORS configured for: {cors_origins}")
    
    # ========================================================================
    # SECTION 3: Middleware Stack Registration
    # ========================================================================
    
    # CRITICAL: Register middleware in REVERSE order (bottom → top)
    # Because middleware is applied as a stack
    
    # 5. MLflow (top - only for successful business operations)
    app.add_middleware(MLflowTrackingMiddleware, environment=env)
    
    # 4. Observability (logging, tracing, metrics)
    app.add_middleware(ObservabilityMiddleware, environment=env)
    
    # 3. Performance monitoring (latency-aware auto-disable)
    app.add_middleware(PerformanceMonitoringMiddleware, environment=env)
    
    # 2. Error handling (catches all downstream errors)
    app.add_middleware(ErrorHandlingMiddleware, environment=env)
    
    # 1. Authentication (fail fast for unauthorized)
    app.add_middleware(AdminAuthMiddleware, enable_rate_limit=(env == "production"))
    
    logger.info("[App] Middleware stack initialized (auth → error → performance → observability → mlflow)")
    
    # ========================================================================
    # SECTION 4: Router Registration
    # ========================================================================
    
    # Pipeline operations
    app.include_router(
        pipeline_router,
        prefix="/api/v1",
        tags=["pipeline"]
    )
    
    # Monitoring and metrics
    app.include_router(
        monitoring_router,
        prefix="/api/v1",
        tags=["monitoring"]
    )
    
    # Admin operations
    app.include_router(
        admin_router,
        prefix="/api/v1",
        tags=["admin"]
    )
    
    logger.info("[App] Routers registered: pipeline, monitoring, admin")
    
    # ========================================================================
    # SECTION 5: Health Check Endpoints
    # ========================================================================
    
    @app.get("/health", tags=["health"])
    async def health_check():
        """Simple health check for Kubernetes probes"""
        return {"status": "healthy", "version": API_VERSION}
    
    @app.get("/ready", tags=["health"])
    async def readiness_check():
        """Readiness check - verify dependencies"""
        try:
            # Check config loading
            config_loader.load_pipeline_config()
            
            return {"ready": True, "version": API_VERSION}
        except Exception as e:
            logger.error(f"[App] Readiness check failed: {e}")
            return JSONResponse(
                status_code=503,
                content={"ready": False, "error": str(e)}
            )
    
    @app.get("/", tags=["root"])
    async def root():
        """API info endpoint"""
        return {
            "name": "RAG Admin Pipeline API",
            "version": API_VERSION,
            "environment": env,
            "docs": "/docs",
            "redoc": "/redoc"
        }
    
    logger.info("[App] Health endpoints registered")
    
    # ========================================================================
    # SECTION 6: Exception Handlers
    # ========================================================================
    
    @app.exception_handler(Exception)
    async def global_exception_handler(request, exc):
        """Catch-all exception handler"""
        error_id = f"err_{int(asyncio.get_event_loop().time() * 1000)}"
        logger.error(f"[App] Unhandled exception {error_id}: {str(exc)}")
        
        if env == "development":
            import traceback
            traceback.print_exc()
        
        return JSONResponse(
            status_code=500,
            content={
                "error": "Internal server error",
                "error_id": error_id,
                "detail": str(exc) if env == "development" else None
            }
        )
    
    logger.info("[App] Exception handlers registered")
    
    # ========================================================================
    # SECTION 7: Return Configured App
    # ========================================================================
    
    logger.info(f"[App] Application initialization complete - {env.upper()}")
    
    return app


# ============================================================================
# SECTION 8: Lifecycle Event Handlers
# ============================================================================

async def _on_startup(app: FastAPI, environment: str) -> None:
    """
    Application startup event.
    Initialize resources, connections, and state.
    """
    logger.info("[App] Startup event triggered")
    
    # Load and validate all configs at startup
    try:
        config_loader = get_config_loader()
        config_loader.load_pipeline_config()
        config_loader.load_tools_config()
        config_loader.load_monitoring_config()
        logger.info("[App] All configurations loaded and validated")
    except Exception as e:
        logger.error(f"[App] Config validation failed: {e}")
        raise
    
    # Initialize monitoring in production
    if environment == "production":
        logger.info("[App] Production mode - initializing monitoring systems")
        # [PRODUCTION]: Initialize Prometheus, MLflow, etc.
    
    logger.info("[App] Startup complete - API ready for requests")


async def _on_shutdown(app: FastAPI, environment: str) -> None:
    """
    Application shutdown event.
    Cleanup resources, flush metrics, close connections.
    """
    logger.info("[App] Shutdown event triggered")
    
    # Flush any pending metrics
    logger.info("[App] Flushing pending metrics")
    
    # Close connections
    logger.info("[App] Closing resource connections")
    
    logger.info("[App] Shutdown complete")


# ============================================================================
# SECTION 9: Configuration Helpers
# ============================================================================

def _get_cors_origins(environment: str) -> list:
    """
    Get CORS allowed origins based on environment.
    
    Args:
        environment: Current environment
        
    Returns:
        List of allowed origins
    """
    cors_config = {
        "development": ["*"],  # Allow all in dev
        "test": ["http://localhost:3000", "http://localhost:8000"],
        "production": [
            os.getenv("FRONTEND_URL", "https://example.com"),
            os.getenv("ADMIN_URL", "https://admin.example.com")
        ]
    }
    
    return cors_config.get(environment, ["http://localhost:3000"])


# ============================================================================
# SECTION 10: Entry Point
# ============================================================================

# Create app instance for uvicorn
app = create_app()


if __name__ == "__main__":
    """
    Development server startup.
    
    Usage:
        python main.py
    
    Or use uvicorn directly:
        uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
    """
    import uvicorn
    
    environment = os.getenv("ENVIRONMENT", "development")
    
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=(environment == "development"),
        log_level="info"
    )
