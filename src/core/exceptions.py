"""
exceptions.py >>> Custom exception classes
-------------
Custom exceptions for pipeline, useful for future error handling.
[DEPLOYMENT]: Categorize exceptions, error codes.
[PRODUCTION]: Integrate with logger, monitoring.
"""
class PipelineException(Exception):
    pass
class ToolException(Exception):
    pass
