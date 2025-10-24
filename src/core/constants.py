# Application constants
"""
Application Constants
=====================

"Centralized constant definitions for all modules.
Prevents magic numbers scattered across codebase.
Single point of change for limits, defaults, and magic values.

INPUT: None (configuration source)
OUTPUT:
  - Batch size constants
  - File size limits
  - Supported file types
  - Environment definitions
  - Timeout values

- Senior Dev Note: Any magic number should be here - makes debugging easier
- CI/CD: Changing constants here validates all downstream usages
- Performance: Constants are pre-compiled, zero runtime cost
"""

# Environment Definitions
ENVIRONMENTS = ["development", "test", "production"]
DEFAULT_ENVIRONMENT = "development"

# File Handling
MAX_FILE_SIZE_MB = 100
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
ALLOWED_FILE_TYPES = {".pdf", ".txt", ".json", ".jpg", ".jpeg", ".png", ".csv"}
ALLOWED_MIME_TYPES = {
    "application/pdf",
    "text/plain",
    "application/json",
    "image/jpeg",
    "image/png",
    "text/csv"
}

# Pipeline Processing
DEFAULT_BATCH_SIZE = 32
MAX_BATCH_SIZE = 256
MIN_BATCH_SIZE = 1

# Concurrency
DEFAULT_MAX_CONCURRENCY = 5
MAX_CONCURRENCY = 50

# Timeouts (seconds)
DEFAULT_TIMEOUT_SEC = 300  # 5 minutes
MAX_TIMEOUT_SEC = 1800    # 30 minutes
INGESTION_TIMEOUT_SEC = 600
EMBEDDING_TIMEOUT_SEC = 300

# Performance Thresholds
DEFAULT_LATENCY_THRESHOLD_MS = 100
DEFAULT_CPU_THRESHOLD_PERCENT = 80
DEFAULT_MEMORY_THRESHOLD_PERCENT = 85

# Monitoring
DEFAULT_SAMPLING_RATE = 0.1  # 10% of requests
MONITORING_CHECK_INTERVAL_SEC = 5
DEFAULT_HISTORY_SIZE = 100

# Rate Limiting
DEFAULT_RATE_LIMIT_PER_MINUTE = 60
DEFAULT_RATE_LIMIT_PER_HOUR = 1000

# Cache
DEFAULT_CACHE_TTL_SEC = 300  # 5 minutes
SESSION_CACHE_TTL_SEC = 3600  # 1 hour

# Logging
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
DEBUG_LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s"

# Error Codes
ERROR_CODE_VALIDATION = "ERR_VALIDATION"
ERROR_CODE_NOT_FOUND = "ERR_NOT_FOUND"
ERROR_CODE_CONFLICT = "ERR_CONFLICT"
ERROR_CODE_INTERNAL = "ERR_INTERNAL"
ERROR_CODE_UNAVAILABLE = "ERR_UNAVAILABLE"
