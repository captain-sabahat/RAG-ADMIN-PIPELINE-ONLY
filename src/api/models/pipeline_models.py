"""
pipeline_models.py >>> Pipeline execution models
------------------
Defines request/response Pydantic models for pipeline API.
[DEPLOYMENT]: Add validation, error schemas.
[PRODUCTION]: Document fields, enforce types.
"""
from pydantic import BaseModel, Field

class PipelineExecuteRequest(BaseModel):
    files: list[str] = Field(..., description="List of input file paths or URLs.")

class PipelineExecuteResponse(BaseModel):
    result: dict = Field(..., description="Result of pipeline execution.")
