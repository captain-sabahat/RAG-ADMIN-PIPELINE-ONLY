# Request payload validation

"""
Request Validator
=================

"FastAPI request body and query parameter validation.
Validates structure, types, and constraints ONLY - not business logic.
Uses Pydantic models for type safety and automatic OpenAPI generation.

SCOPE:
✓ Request schema validation
✓ Required field presence
✓ Type constraints
✓ Value ranges

✗ Business logic validation (belongs to routers)
✗ Cross-field validation (belongs to models with validators)
✗ Pipeline-specific validation (belongs to pipeline nodes)

- Senior Dev Note: Keep simple - let Pydantic handle most validation
- CI/CD: Pydantic auto-generates OpenAPI, breaking changes = API contract breach
- Performance: Pydantic C extensions make validation <0.1ms per request
"""

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, validator, ValidationError
from fastapi import HTTPException


class RequestValidator:
    """
    Custom request validation beyond Pydantic schema validation.
    Handles cross-field validation and business constraints.
    """
    
    def __init__(self):
        """Initialize with tracking metrics"""
        self.validation_count = 0
        self.validation_errors = []
    
    def validate_pipeline_execute_request(self, request_data: Dict[str, Any]) -> None:
        """
        Custom validation for pipeline execution requests.
        
        Args:
            request_data: Request body as dictionary
            
        Raises:
            HTTPException: If validation fails
        """
        self.validation_count += 1
        
        # Validate presence of required fields
        if "files" not in request_data:
            self._raise_validation_error(422, "Missing required field: 'files'")
        
        # Validate files is list
        files = request_data.get("files")
        if not isinstance(files, list):
            self._raise_validation_error(422, "'files' must be a list")
        
        # Validate files is not empty
        if len(files) == 0:
            self._raise_validation_error(422, "'files' cannot be empty")
        
        # Validate each file is string
        for i, file in enumerate(files):
            if not isinstance(file, str):
                self._raise_validation_error(422, f"files[{i}] must be string, got {type(file).__name__}")
            
            # Validate file path is not empty
            if not file.strip():
                self._raise_validation_error(422, f"files[{i}] cannot be empty string")
        
        # Validate optional config field if present
        if "config" in request_data:
            config = request_data.get("config")
            if config is not None and not isinstance(config, dict):
                self._raise_validation_error(422, "'config' must be dictionary or null")
    
    def validate_migration_request(self, request_data: Dict[str, Any]) -> None:
        """
        Custom validation for vector DB migration requests.
        
        Args:
            request_data: Request body as dictionary
            
        Raises:
            HTTPException: If validation fails
        """
        self.validation_count += 1
        
        required_fields = ["source_db", "target_db"]
        for field in required_fields:
            if field not in request_data:
                self._raise_validation_error(422, f"Missing required field: '{field}'")
        
        # Validate source != target
        if request_data.get("source_db") == request_data.get("target_db"):
            self._raise_validation_error(
                422,
                "source_db and target_db cannot be the same"
            )
        
        # Validate batch_size if provided
        if "batch_size" in request_data:
            batch_size = request_data.get("batch_size")
            if not isinstance(batch_size, int) or batch_size <= 0:
                self._raise_validation_error(422, "batch_size must be positive integer")
            
            if batch_size > 10000:
                self._raise_validation_error(422, "batch_size too large (max: 10000)")
    
    def validate_query_params(self, **params) -> None:
        """
        Validate query parameters.
        
        Args:
            **params: Query parameters to validate
            
        Raises:
            HTTPException: If validation fails
        """
        # Validate 'limit' if present
        if "limit" in params and params["limit"] is not None:
            try:
                limit = int(params["limit"])
                if limit <= 0 or limit > 1000:
                    self._raise_validation_error(422, "limit must be between 1 and 1000")
            except (ValueError, TypeError):
                self._raise_validation_error(422, "limit must be integer")
        
        # Validate 'offset' if present
        if "offset" in params and params["offset"] is not None:
            try:
                offset = int(params["offset"])
                if offset < 0:
                    self._raise_validation_error(422, "offset must be non-negative")
            except (ValueError, TypeError):
                self._raise_validation_error(422, "offset must be integer")
    
    def _raise_validation_error(self, status_code: int, detail: str) -> None:
        """
        Raise HTTPException with validation error.
        
        Args:
            status_code: HTTP status code
            detail: Error message
            
        Raises:
            HTTPException: Always
        """
        error_entry = {"status": status_code, "detail": detail}
        self.validation_errors.append(error_entry)
        
        raise HTTPException(status_code=status_code, detail=detail)
    
    def get_validation_stats(self) -> Dict[str, Any]:
        """Get validation statistics for monitoring"""
        return {
            "total_validations": self.validation_count,
            "total_errors": len(self.validation_errors),
            "error_rate": len(self.validation_errors) / self.validation_count if self.validation_count > 0 else 0
        }


# Pydantic validators for auto-validation
# These are used by FastAPI/Pydantic for request body validation

class PaginationParams(BaseModel):
    """
    Common pagination parameters with validation.
    Reusable across endpoints.
    """
    limit: int = Field(default=10, ge=1, le=1000, description="Number of results")
    offset: int = Field(default=0, ge=0, description="Number of results to skip")
    
    @validator("limit")
    def validate_limit(cls, v):
        """Custom limit validation"""
        if v % 10 != 0:
            # Optional: require multiples of 10 for database optimization
            pass
        return v


class FilterParams(BaseModel):
    """
    Common filter parameters with validation.
    Reusable across endpoints.
    """
    search: Optional[str] = Field(None, max_length=100, description="Search term")
    status: Optional[str] = Field(None, regex="^(success|failed|running)$", description="Status filter")
    date_from: Optional[str] = Field(None, description="Start date (ISO format)")
    date_to: Optional[str] = Field(None, description="End date (ISO format)")
    
    @validator("search")
    def validate_search(cls, v):
        """Validate search term"""
        if v and len(v.strip()) == 0:
            raise ValueError("search term cannot be empty")
        return v
