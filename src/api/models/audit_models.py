# Audit log models
"""
"Audit Models

Schema for all audit events and traceability objects covering the pipeline's
lifecycle: admin, file, embedding, upsert. 
Designed for streaming and batch queries by both APIs and auditor tools.
CI/CD: Changes force downstream update of audit dashboards."

- Senior Dev Note: Audit events must never be edited post-facto—immutability and traceability matter most.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, List

class AuditLogEntry(BaseModel):
    event_id: str = Field(..., description="Unique audit event ID")
    timestamp: str = Field(..., description="Event time (ISO)")
    admin_id: Optional[str] = Field(None, description="Originating admin")
    event_type: str = Field(..., description="Type (update, delete, migrate, login, etc.)")
    target: str = Field(..., description="Object affected (file, db, config, etc.)")
    details: Dict[str, str] = Field(default_factory=dict)
    status: str = Field(..., description="success/failed")
    request_id: Optional[str] = Field(None, description="Trace ID for request correlation")

class AuditResponse(BaseModel):
    count: int = Field(..., description="Number of audit events returned")
    entries: List[AuditLogEntry]
