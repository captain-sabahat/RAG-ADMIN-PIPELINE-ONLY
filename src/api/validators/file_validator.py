# Async file validation

"""
File Validator
==============

"API-level file validation for upload requests.
Validates file presence, type, size, and metadata ONLY.
Does NOT perform data quality checks - that's in tools/preprocessing/data_quality_validator.py"

SCOPE:
✓ File exists
✓ File type is allowed
✓ File size is within limits
✓ File metadata is present

✗ File content quality (belongs to tools/preprocessing)
✗ Data parsing validation (belongs to ingestion_node)
✗ Semantic validation (belongs to tools/preprocessing)

- Senior Dev Note: Keep this thin - validation at API boundary only
- CI/CD: Test against FileValidator directly, mock in router tests
- Performance: ~0.5ms per file, scales linearly with file count
"""

import os
import mimetypes
from typing import List, Tuple, Dict, Any
from fastapi import HTTPException


class FileValidator:
    """
    Validates file uploads at API boundary.
    Rejects invalid files before they reach pipeline.
    """
    
    # Configuration constants
    ALLOWED_EXTENSIONS = {".pdf", ".txt", ".json", ".jpg", ".jpeg", ".png", ".csv"}
    MAX_FILE_SIZE_MB = 100
    ALLOWED_MIME_TYPES = {
        "application/pdf",
        "text/plain",
        "application/json",
        "image/jpeg",
        "image/png",
        "text/csv"
    }
    
    def __init__(self):
        """Initialize validator with cached configuration"""
        self.max_file_size_bytes = self.MAX_FILE_SIZE_MB * 1024 * 1024
        self.validation_stats = {
            "total_validations": 0,
            "valid_files": 0,
            "invalid_files": 0,
            "errors": {}
        }
    
    def validate_files(self, file_paths: List[str]) -> Tuple[bool, List[str], List[str]]:
        """
        Validate multiple file paths.
        
        Args:
            file_paths: List of file paths or URLs to validate
            
        Returns:
            Tuple of (all_valid, valid_files, error_messages)
        """
        self.validation_stats["total_validations"] += 1
        
        valid_files = []
        error_messages = []
        
        for file_path in file_paths:
            is_valid, error = self.validate_file(file_path)
            
            if is_valid:
                valid_files.append(file_path)
                self.validation_stats["valid_files"] += 1
            else:
                error_messages.append(error)
                self.validation_stats["invalid_files"] += 1
                
                # Track error types for metrics
                error_key = error.split(":")[0]  # Get error category
                self.validation_stats["errors"][error_key] = \
                    self.validation_stats["errors"].get(error_key, 0) + 1
        
        return len(error_messages) == 0, valid_files, error_messages
    
    def validate_file(self, file_path: str) -> Tuple[bool, str]:
        """
        Validate single file.
        
        Args:
            file_path: Path or URL of file to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check 1: File path is not empty
        if not file_path or not isinstance(file_path, str):
            return False, "File path must be non-empty string"
        
        # Check 2: File exists (skip for URLs)
        if not file_path.startswith("http"):
            if not os.path.isfile(file_path):
                return False, f"File not found: {file_path}"
        
        # Check 3: File extension is allowed
        _, ext = os.path.splitext(file_path)
        if ext.lower() not in self.ALLOWED_EXTENSIONS:
            return False, f"File type not allowed: {ext} (allowed: {self.ALLOWED_EXTENSIONS})"
        
        # Check 4: File size is within limit (skip for URLs)
        if not file_path.startswith("http"):
            try:
                file_size = os.path.getsize(file_path)
                if file_size > self.max_file_size_bytes:
                    return False, f"File too large: {file_size / 1024 / 1024:.1f}MB (max: {self.MAX_FILE_SIZE_MB}MB)"
            except OSError as e:
                return False, f"Cannot read file: {str(e)}"
        
        # Check 5: MIME type validation (if we can determine it)
        mime_type, _ = mimetypes.guess_type(file_path)
        if mime_type and mime_type not in self.ALLOWED_MIME_TYPES:
            return False, f"MIME type not allowed: {mime_type}"
        
        return True, ""
    
    def validate_file_for_upload(self, filename: str, file_size: int) -> None:
        """
        Validate file metadata before upload (for streaming uploads).
        
        Args:
            filename: Original filename from client
            file_size: Total file size in bytes
            
        Raises:
            HTTPException: If validation fails
        """
        # Check extension
        _, ext = os.path.splitext(filename)
        if ext.lower() not in self.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=422,
                detail=f"File type '{ext}' not allowed. Supported: {self.ALLOWED_EXTENSIONS}"
            )
        
        # Check size
        if file_size > self.max_file_size_bytes:
            raise HTTPException(
                status_code=413,
                detail=f"File size {file_size / 1024 / 1024:.1f}MB exceeds limit of {self.MAX_FILE_SIZE_MB}MB"
            )
    
    def get_validation_stats(self) -> Dict[str, Any]:
        """Get validation statistics for monitoring"""
        return {
            **self.validation_stats,
            "success_rate": (
                self.validation_stats["valid_files"] / self.validation_stats["total_validations"]
                if self.validation_stats["total_validations"] > 0 else 0
            )
        }
