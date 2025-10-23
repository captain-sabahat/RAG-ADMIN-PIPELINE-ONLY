"""
pipeline_router.py >>> Async pipeline execution endpoints
------------------
POST endpoint to execute pre-RAG pipeline on uploaded files.
[DEPLOYMENT]: Add async, file uploads, structured response, authentication.
[PRODUCTION]: Audit logging, metrics, request validation.
"""
from fastapi import APIRouter, Request, HTTPException
from ...pipeline.graph_builder import PipelineGraph
from ...core.config_loader import load_pipeline_config

router = APIRouter()

@router.post("/execute")
async def execute_pipeline(request: Request):
    # [DEPLOYMENT]: Parse file uploads, use async.
    data = await request.json()
    files = data.get("files", [])
    if not files:
        raise HTTPException(status_code=422, detail="No files provided")
    config = load_pipeline_config()
    graph = PipelineGraph(config)
    result = graph.run(files)
    return {"result": result}
