# Core utilities

"""
Core Module Package Initialization
===================================

"Central hub for all core utilities: logging, config, exceptions, types, and registry.
This is the foundation layer that all other modules depend on.
Keep this file thin to avoid circular imports."

EXPORTS:
- Core utilities for logging, config, exceptions
- Type definitions
- Global registry for tool/plugin management

INPUT: None (base layer)
OUTPUT:
  - Logger instances (via get_logger)
  - Config loaders (via ConfigLoader)
  - Exception classes
  - Type aliases
  
- Senior Dev Note: Changes here cascade everywhere - test extensively
- CI/CD: This is a dependency for all smoke tests
- Performance: Imports are cached by Python, minimal overhead
"""

from .logger import get_logger
from .config_loader import get_config_loader, ConfigLoader
from .exceptions import PipelineException, ToolException, ValidationException
from .types import NodeName, ToolConfig, PipelineState
from .registry import ToolRegistry
from .constants import (
    DEFAULT_BATCH_SIZE,
    MAX_FILE_SIZE_MB,
    ALLOWED_FILE_TYPES,
    ENVIRONMENTS
)

__all__ = [
    # Logging
    "get_logger",
    
    # Configuration
    "get_config_loader",
    "ConfigLoader",
    
    # Exceptions
    "PipelineException",
    "ToolException",
    "ValidationException",
    
    # Types
    "NodeName",
    "ToolConfig",
    "PipelineState",
    
    # Registry
    "ToolRegistry",
    
    # Constants
    "DEFAULT_BATCH_SIZE",
    "MAX_FILE_SIZE_MB",
    "ALLOWED_FILE_TYPES",
    "ENVIRONMENTS"
]
