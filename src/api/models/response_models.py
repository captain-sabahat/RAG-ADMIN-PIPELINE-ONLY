# Standard API responses

"""
"General/Payload Response Models

Standardizes all non-business-logic responses: success, error, and generic API payloads.
Required for OpenAPI generator, frontend integration, and supporting
multi-language client libraries.
CI/CD: Strict checking for backward compatibility (no breaking field changes)."

- Senior Dev Note: Treat these as your 'public contract'—breaking changes ripple everywhere!
"""

from pydantic import BaseModel, Field
from typing import Optional, Any

class SuccessResponse(BaseModel):
    message: str = Field(..., description="Short description of success")
    detail: Optional[Any] = None

class ErrorResponse(BaseModel):
    error: str = Field(..., description="Short error key")
    detail: Optional[Any] = None
    error_id: Optional[str] = Field(None, description="Traceable error code")

class GenericAPIResponse(BaseModel):
    status: str = Field(..., description="API call status (success/error)")
    payload: Optional[Any] = None
    error: Optional[ErrorResponse] = None
