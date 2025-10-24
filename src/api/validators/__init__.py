# Input validation

"""
Validators Package Initialization
==================================

"FastAPI request/response validation layer using Pydantic and custom validators.
This package handles only API-level validation (schema, type, constraints).
Data quality validation lives in tools/preprocessing/data_quality_validator.py.

DO NOT add data quality logic here - separation of concerns is critical for testing."

- Senior Dev Note: Validators validate contracts, not business logic
- CI/CD: Changes here trigger API schema tests and client library regeneration
- Performance: <1ms overhead per validation due to Pydantic's C extensions
"""

from .file_validator import FileValidator
from .request_validator import RequestValidator

__all__ = ["FileValidator", "RequestValidator"]

# Shared validator instances (singleton pattern to reduce memory)
file_validator = FileValidator()
request_validator = RequestValidator()
