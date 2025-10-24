"""
exceptions.py >>> Custom exception classes
-------------
Custom exceptions for pipeline, useful for future error handling.
[DEPLOYMENT]: Categorize exceptions, error codes.
[PRODUCTION]: Integrate with logger, monitoring.

"Application-specific exception hierarchy.
Enables precise error handling and type-safe exception catching.

INPUT: None (defined exceptions)
OUTPUT:
  - Custom exception classes
  - Error context information
  - Traceable error codes

- Senior Dev Note: Exceptions are your API contract - changes here break downstream error handling
- CI/CD: New exception types need corresponding test cases
- Performance: Exception creation is cheap, raising is the cost
"""
class PipelineException(Exception):
    """
    Base exception for all pipeline-related errors.
    
    Attributes:
        message: Error description
        node_name: Name of failed node
        directory: Code module/file where error occurred
    """
    
    def __init__(self, message: str, node_name: str = None, directory: str = None):
        self.message = message
        self.node_name = node_name
        self.directory = directory
        super().__init__(self.message)
    
    def __str__(self):
        parts = [f"PipelineException: {self.message}"]
        if self.node_name:
            parts.append(f"Node: {self.node_name}")
        if self.directory:
            parts.append(f"Location: {self.directory}")
        return " | ".join(parts)

class ToolException(Exception):
    """Exception for tool-specific failures"""
    
    def __init__(self, message: str, tool_type: str = None, tool_name: str = None):
        self.message = message
        self.tool_type = tool_type  # embeddings, ingestion, etc.
        self.tool_name = tool_name
        super().__init__(self.message)


class ValidationException(Exception):
    """Exception for data validation failures"""
    
    def __init__(self, message: str, field: str = None, value: Any = None):
        self.message = message
        self.field = field
        self.value = value
        super().__init__(self.message)


class ConfigurationException(Exception):
    """Exception for configuration errors"""
    
    pass

class CircuitBreakerException(Exception):
    """Exception raised when circuit breaker is open"""
    
    def __init__(self, node_name: str, reason: str):
        self.node_name = node_name
        self.reason = reason
        super().__init__(f"Circuit breaker open for {node_name}: {reason}")