# Admin metadata models

"""
"Admin Models

Defines all request/response schemas for privileged/admin operations 
(e.g. login, migration triggers, admin config).
All models MUST enforce minimal PII for auditability.
CI/CD: Any field change triggers e2e and security tests."

- Senior Dev Note: Keep admin and user roles/federation separate for security review.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict

class AdminLoginRequest(BaseModel):
    username: str = Field(..., description="Admin login username")
    password: str = Field(..., description="Admin login password")

class AdminLoginResponse(BaseModel):
    token: str = Field(..., description="JWT or session token")
    valid_until: Optional[str] = Field(None, description="Session expiration in ISO format")

class AdminStatusResponse(BaseModel):
    admin_id: str
    role: str
    permissions: List[str]
    active_sessions: int
    environment: str
    version: str

class MigrationTriggerRequest(BaseModel):
    source_db: str
    target_db: str
    batch_size: int = 1000
    dry_run: bool = False

class MigrationTriggerResponse(BaseModel):
    migration_id: str
    started_at: str
    status: str
    estimated_completion: Optional[str] = None
