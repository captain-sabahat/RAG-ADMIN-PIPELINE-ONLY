"""
pipeline_models.py >>> Pipeline execution models
------------------
Defines request/response Pydantic models for pipeline API.
[DEPLOYMENT]: Add validation, error schemas.
[PRODUCTION]: Document fields, enforce types.

Input/output types for core pipeline operations, such as
execution requests, validation, and status reporting.
Focus on forward/backward compatibility and clear type constraints.
CI/CD: Pipeline contract tests auto-generated from these models."
"""
from pydantic import BaseModel, Field
from typing import List, Dict, Optional

class PipelineExecuteRequest(BaseModel):
    files: list[str] = Field(..., description="List of input file paths or URLs.")
    config: Optional[Dict] = Field(None, description="Optional per-run config override")

class PipelineExecuteResponse(BaseModel):
    run_id: str
    status: str
    results: Optional[List[Dict]] = None
    started_at: str
    completed_at: Optional[str] = None

class PipelineStatusResponse(BaseModel):
    run_id: str
    current_node: str
    status: str
    errors: Optional[List[Dict]] = None
    node_health: Dict[str, str]

class HistoryEntry(BaseModel):
    run_id: str
    started_at: str
    duration_sec: float
    status: str
    summary: Optional[Dict] = None

class PipelineHistoryResponse(BaseModel):
    count: int
    entries: List[HistoryEntry]