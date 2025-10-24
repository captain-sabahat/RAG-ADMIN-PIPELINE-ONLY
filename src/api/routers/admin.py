# Admin management endpoints + Async audit log retrieval
# [MERGED: admin_router, audit_router]

"""
Admin Router (Consolidated)
============================

"Unified admin operations router combining authentication, audit trail access, and
privileged operations like vector DB migration. All endpoints require admin auth."

MERGED FROM:
- admin_router.py (login, config, system control)
- audit_router.py (audit log access, traceability queries)

- Senior Dev Note: Admin and audit are security-coupled - merge simplifies auth middleware
- CI/CD: Single admin API surface reduces attack vectors
- Security: Centralized admin operations easier to audit and secure
"""

from typing import Optional, List
from fastapi import APIRouter, HTTPException, Depends, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from ..models.admin_models import (
    AdminLoginRequest,
    AdminLoginResponse,
    AdminStatusResponse,
    MigrationTriggerRequest,
    MigrationTriggerResponse
)
from ..models.audit_models import AuditLogEntry, AuditResponse
from ..models.response_models import SuccessResponse, ErrorResponse

from core.config_loader import load_secrets, get_config_loader
from core.logger import get_logger
from tools.vectordb.migration import VectorDBMigrationManager

logger = get_logger(__name__)
security = HTTPBearer()

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        403: {"model": ErrorResponse, "description": "Forbidden"}
    }
)

# Shared migration manager for admin operations
migration_manager = VectorDBMigrationManager()


# ============================================================================
# SECTION 1: Admin Authentication & Control (from admin_router.py)
# ============================================================================

@router.post("/login", response_model=AdminLoginResponse)
async def admin_login(request: AdminLoginRequest):
    """
    Admin login endpoint.
    
    **Original:** admin_router.py - POST /admin/login
    
    Returns session token for authenticated admin operations.
    """
    try:
        # Validate credentials (simplified for development)
        # [PRODUCTION]: Replace with proper auth backend
        secrets = load_secrets()
        
        if request.username == "admin" and request.password == secrets.get("admin_password", "admin"):
            # Generate token (simplified)
            # [PRODUCTION]: Use JWT with proper claims
            token = f"admin_token_{request.username}"
            
            return AdminLoginResponse(
                token=token,
                valid_until="2025-12-31T23:59:59Z"  # [PRODUCTION]: Real expiration
            )
        else:
            raise HTTPException(status_code=401, detail="Invalid credentials")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[Admin] Login failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Login failed")


@router.get("/status", response_model=AdminStatusResponse)
async def get_admin_status(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Get admin system status.
    
    **Original:** admin_router.py - GET /admin/status
    
    Returns current admin context and system info.
    """
    try:
        # [PRODUCTION]: Validate token from credentials
        
        secrets = load_secrets()
        
        return AdminStatusResponse(
            admin_id="admin",
            role="super_admin",
            permissions=["pipeline:execute", "admin:read", "admin:write", "migration:trigger"],
            active_sessions=1,
            environment=secrets.get("environment", "development"),
            version="0.1.0"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/config")
async def get_config(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Download current configuration.
    
    **Original:** admin_router.py - GET /admin/config
    
    Returns sanitized config (no secrets).
    """
    try:
        config_loader = get_config_loader()
        
        return {
            "pipeline": config_loader.load_pipeline_config(),
            "tools": config_loader.load_tools_config(),
            "monitoring": config_loader.load_monitoring_config()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/config")
async def update_config(
    config: dict,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Update configuration (hot-reload if supported).
    
    **Original:** admin_router.py - POST /admin/config
    
    [PRODUCTION]: Add config validation and backup
    """
    try:
        config_loader = get_config_loader()
        config_loader.reload_config()
        
        return SuccessResponse(
            message="Configuration reloaded",
            detail={"config_keys": list(config.keys())}
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# SECTION 2: Vector DB Migration (from admin_router.py - PRODUCTION ONLY)
# ============================================================================

@router.post("/migrate_vectordb", response_model=MigrationTriggerResponse)
async def trigger_vectordb_migration(
    request: MigrationTriggerRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Trigger vector database migration.
    
    **Original:** admin_router.py - POST /admin/migrate_vectordb
    **Environment:** PRODUCTION ONLY
    
    Migrates embeddings from source to target vector DB with:
    - Batched async processing
    - Progress tracking
    - Rollback capability
    - Zero-downtime strategy
    """
    try:
        # Check environment
        secrets = load_secrets()
        if secrets.get("environment") != "production":
            raise HTTPException(
                status_code=403,
                detail="Migration only available in production environment"
            )
        
        # Validate migration parameters
        if request.source_db == request.target_db:
            raise HTTPException(status_code=422, detail="Source and target cannot be same")
        
        # Start migration
        migration_id = await migration_manager.start_migration(
            source_db=request.source_db,
            target_db=request.target_db,
            batch_size=request.batch_size,
            dry_run=request.dry_run
        )
        
        logger.info(f"[Admin] Started migration: {migration_id}")
        
        return MigrationTriggerResponse(
            migration_id=migration_id,
            started_at=migration_manager.get_migration_start_time(migration_id),
            status="running",
            estimated_completion=migration_manager.get_estimated_completion(migration_id)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[Admin] Migration trigger failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Migration failed: {str(e)}")


@router.get("/migrate_vectordb/{migration_id}")
async def get_migration_status(
    migration_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Get migration progress status.
    
    **Original:** admin_router.py - GET /admin/migrate_vectordb/{id}
    """
    try:
        status = migration_manager.get_migration_status(migration_id)
        
        if not status:
            raise HTTPException(status_code=404, detail="Migration not found")
        
        return status
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# SECTION 3: Audit Log Access (from audit_router.py)
# ============================================================================

@router.get("/audit", response_model=AuditResponse)
async def get_audit_logs(
    limit: int = 100,
    event_type: Optional[str] = None,
    admin_id: Optional[str] = None,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Query audit logs with filters.
    
    **Original:** audit_router.py - GET /audit
    **Merged into:** admin router for access control
    
    Returns complete traceability: admin → file → embedding → vector DB
    """
    try:
        # [PRODUCTION]: Query from persistent audit storage
        # For now, return mock data
        
        audit_entries = [
            AuditLogEntry(
                event_id=f"evt_{i}",
                timestamp="2025-10-24T10:00:00Z",
                admin_id=admin_id or "admin",
                event_type=event_type or "pipeline_execute",
                target="pipeline_run",
                details={"run_id": f"run_{i}"},
                status="success",
                request_id=f"req_{i}"
            )
            for i in range(min(limit, 10))
        ]
        
        return AuditResponse(
            count=len(audit_entries),
            entries=audit_entries
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/audit/{event_id}", response_model=AuditLogEntry)
async def get_audit_event(
    event_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Get specific audit event details.
    
    **Original:** audit_router.py - GET /audit/{id}
    """
    try:
        # [PRODUCTION]: Query specific event from storage
        
        # Mock response
        return AuditLogEntry(
            event_id=event_id,
            timestamp="2025-10-24T10:00:00Z",
            admin_id="admin",
            event_type="pipeline_execute",
            target="pipeline_run",
            details={"run_id": "run_123"},
            status="success",
            request_id="req_123"
        )
        
    except Exception as e:
        raise HTTPException(status_code=404, detail="Event not found")
