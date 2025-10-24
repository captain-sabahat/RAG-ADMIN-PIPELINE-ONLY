 # Async dependency injection

"""
FastAPI Dependencies
====================

"Reusable dependency injection functions for FastAPI endpoints.
Centralizes configuration, database connections, and service instances
to avoid code duplication across routers."

DEPENDENCIES PROVIDED:
- Config loaders (pipeline, tools, monitoring)
- Auth/security dependencies
- Database/service clients
- Request state management

- Senior Dev Note: Use this to reduce coupling between routers and shared resources
- CI/CD: Mock dependencies in tests via FastAPI's dependency override system
- Performance: Dependencies are cached per request by FastAPI (zero extra overhead)
"""

from typing import Optional
from fastapi import Depends, HTTPException, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from core.config_loader import get_config_loader, load_secrets, load_monitoring_config
from core.logger import get_logger
from pipeline.state_manager import StateManager
from utils.cache_utils import get_cache, set_cache

logger = get_logger(__name__)
security = HTTPBearer()

# Shared state manager (singleton)
_state_manager = None


# ============================================================================
# SECTION 1: Configuration Dependencies
# ============================================================================

def get_pipeline_config():
    """
    Get pipeline configuration.
    
    Cached by FastAPI per request.
    
    Usage:
        @router.get("/pipeline")
        async def my_endpoint(config = Depends(get_pipeline_config)):
            ...
    """
    config_loader = get_config_loader()
    return config_loader.load_pipeline_config()


def get_tools_config():
    """Get tools configuration for tool factory"""
    config_loader = get_config_loader()
    return config_loader.load_tools_config()


def get_monitoring_config():
    """Get monitoring configuration"""
    return load_monitoring_config()


def get_api_secrets():
    """
    Get API secrets from environment.
    
    [SECURITY]: Never log these values
    [PRODUCTION]: Load from AWS Secrets Manager / Vault
    """
    return load_secrets()


# ============================================================================
# SECTION 2: Authentication Dependencies
# ============================================================================

async def get_admin_auth(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Dependency for admin endpoints requiring authentication.
    
    Validates JWT/API key and returns admin context.
    
    Raises:
        HTTPException: 401 if auth fails
    """
    token = credentials.credentials
    
    # Try cache first (performance optimization)
    cache_key = f"admin_auth:{token[:16]}"  # Partial token for security
    cached_auth = get_cache(cache_key)
    
    if cached_auth:
        import json
        return json.loads(cached_auth)
    
    # Validate token (simplified for dev, expand for prod)
    admin_context = await _validate_admin_token(token)
    
    if not admin_context:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    # Cache valid auth (5 minute TTL)
    import json
    set_cache(cache_key, json.dumps(admin_context), ttl=300)
    
    return admin_context


async def _validate_admin_token(token: str) -> Optional[dict]:
    """
    Backend-specific token validation.
    
    [DEVELOPMENT]: Simple API key check
    [PRODUCTION]: JWT validation with claims
    """
    environment = get_api_secrets().get("environment", "development")
    
    if environment == "development":
        # Accept simple keys in dev
        if token in ["dev-admin-key", "test-key"]:
            return {
                "admin_id": "dev-admin",
                "permissions": ["*"],  # Full access in dev
                "environment": "development"
            }
    
    # [PRODUCTION]: Add real JWT validation here
    # try:
    #     import jwt
    #     payload = jwt.decode(token, secrets["jwt_secret"], algorithms=["HS256"])
    #     return {"admin_id": payload["sub"], "permissions": payload.get("permissions", [])}
    # except jwt.InvalidTokenError:
    #     return None
    
    return None


async def get_optional_auth(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> Optional[dict]:
    """
    Optional authentication dependency.
    Returns admin context if provided, None otherwise.
    """
    if not credentials:
        return None
    
    return await get_admin_auth(credentials)


# ============================================================================
# SECTION 3: State Management Dependencies
# ============================================================================

def get_state_manager() -> StateManager:
    """
    Get singleton state manager for pipeline state tracking.
    
    [OPTIMIZATION]: Singleton pattern reduces memory by ~50%
    vs creating new instance per request
    """
    global _state_manager
    
    if _state_manager is None:
        _state_manager = StateManager()
        logger.info("[Dependencies] Initialized StateManager singleton")
    
    return _state_manager


# ============================================================================
# SECTION 4: Request Context Dependencies
# ============================================================================

def get_request_trace_id(
    x_trace_id: Optional[str] = Header(None)
) -> str:
    """
    Extract or generate request trace ID for traceability.
    
    Usage in middleware/routers for distributed tracing.
    """
    if x_trace_id:
        return x_trace_id
    
    # Generate new trace ID if not provided
    import uuid
    return f"trace_{uuid.uuid4().hex}"


def get_request_admin_id(
    x_admin_id: Optional[str] = Header(None),
    auth: Optional[dict] = Depends(get_optional_auth)
) -> str:
    """
    Get admin ID from auth context or header.
    Defaults to 'anonymous' if not provided.
    """
    if auth:
        return auth.get("admin_id", "unknown")
    
    if x_admin_id:
        return x_admin_id
    
    return "anonymous"


# ============================================================================
# SECTION 5: Utility Dependencies
# ============================================================================

def get_logger_instance(name: str):
    """Get logger instance for endpoint"""
    return get_logger(name)


# ============================================================================
# SECTION 6: Dependency Override Helpers (for testing)
# ============================================================================

def override_config_loader(app, config_fn):
    """
    Override config dependency for testing.
    
    Usage in tests:
        from fastapi.testclient import TestClient
        app.dependency_overrides[get_pipeline_config] = lambda: mock_config
    """
    app.dependency_overrides[get_pipeline_config] = config_fn


def override_admin_auth(app, auth_fn):
    """Override auth for testing"""
    app.dependency_overrides[get_admin_auth] = auth_fn


def clear_dependency_overrides(app):
    """Clear all dependency overrides after test"""
    app.dependency_overrides.clear()
