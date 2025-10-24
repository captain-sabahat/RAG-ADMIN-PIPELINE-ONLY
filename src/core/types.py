"""
types.py >>> Type definitions & enums
--------
Type aliases and enums for pipeline components.
[DEPLOYMENT]: Add advanced enums, response codes.
[PRODUCTION]: Strict typing, schema generation.

Type Definitions
================

"Shared type aliases and type hints for the application.
Improves type safety and IDE autocomplete across modules.

INPUT: None (type definitions)
OUTPUT:
  - Type aliases
  - Type hints for functions
  - Enum definitions

- Senior Dev Note: Good typing prevents class of errors at static analysis time
- CI/CD: mypy/pyright can validate types before deployment
- Performance: Type hints have zero runtime cost, all compile-time
"""

from typing import TypeVar, Dict, Any, List, Optional, Tuple
from enum import Enum

# Node Names
class NodeName(str, Enum):
    """Pipeline node names"""
    INGESTION = "ingestion"
    PREPROCESSING = "preprocessing"
    CHUNKING = "chunking"
    EMBEDDING = "embedding"
    VECTORDB_UPSERT = "vectordb_upsert"

# Type Aliases
ToolConfig = Dict[str, Any]
PipelineState = Dict[str, Any]
FileList = List[str]
EmbeddingVector = List[float]
ChunkDict = Dict[str, Any]

# Generic types
T = TypeVar('T')
K = TypeVar('K')
V = TypeVar('V')

# Status enums
class ExecutionStatus(str, Enum):
    """Pipeline execution status"""
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"

class NodeHealth(str, Enum):
    """Node health status"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    BROKEN = "broken"
