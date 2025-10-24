"""
logger.py >>> Structured async logging
---------
Development logger: simple stdout print.
[DEPLOYMENT]: Use structlog/loguru, integrate with monitoring.
[PRODUCTION]: Log to files, rotate, add trace IDs.

Logger Configuration
====================

"Centralized logging setup for all modules.
Provides structured logging with proper formatting and level management.

INPUT:
  - Module name (usually __name__)
  - Environment for log level determination
  
OUTPUT:
  - Configured logger instances
  - Structured logs in app.log and errors.log

- Senior Dev Note: Single logger config ensures consistent format across codebase
- CI/CD: Log output is piped to ELK/Datadog/CloudWatch
- Performance: Logger setup happens once, zero overhead per call
"""

import logging
import sys
from typing import Optional
from constants import (
    LOG_FORMAT,
    DEBUG_LOG_FORMAT,
    DEFAULT_ENVIRONMENT
)

# Root logger configuration
_root_logger_configured = False


def configure_root_logger(environment: str = DEFAULT_ENVIRONMENT):
    """Configure root logger for application"""
    global _root_logger_configured
    
    if _root_logger_configured:
        return
    
    root_logger = logging.getLogger()
    
    # Set log level based on environment
    log_level = logging.DEBUG if environment == "development" else logging.INFO
    root_logger.setLevel(log_level)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    
    # Format based on environment
    formatter_str = DEBUG_LOG_FORMAT if environment == "development" else LOG_FORMAT
    formatter = logging.Formatter(formatter_str)
    console_handler.setFormatter(formatter)
    
    root_logger.addHandler(console_handler)
    
    # File handler for app logs
    try:
        file_handler = logging.FileHandler("logs/app.log")
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
    except Exception as e:
        print(f"[Logger] Could not create file handler: {e}")
    
    # File handler for errors
    try:
        error_handler = logging.FileHandler("logs/errors.log")
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(formatter)
        root_logger.addHandler(error_handler)
    except Exception as e:
        print(f"[Logger] Could not create error handler: {e}")
    
    _root_logger_configured = True


def get_logger(name: str) -> logging.Logger:
    """
    Get logger instance for module.
    
    Usage:
        from core.logger import get_logger
        logger = get_logger(__name__)
        logger.info("Message")
    """
    # Configure root if not done
    import os
    env = os.getenv("ENVIRONMENT", "development")
    configure_root_logger(env)
    
    return logging.getLogger(name)
