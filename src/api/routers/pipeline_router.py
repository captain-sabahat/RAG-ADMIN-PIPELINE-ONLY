"""
pipeline_router.py >>> Async pipeline execution endpoints + Fast health check endpoints
------------------

[MERGED: pipeline_router, status_router : Fast health check endpoints]
===============================

"Unified pipeline operations router combining pipeline execution and status monitoring.
Handles all pipeline lifecycle operations with circuit breaker integration and
LangGraph orchestration support. Async-first design for non-blocking operations."

MERGED FROM:
- pipeline_router.py (execution, test run endpoints)
- status_router.py (status, health, history endpoints)

- Senior Dev Note: Pipeline and status are tightly coupled - merge reduces code duplication
- CI/CD: Single source of truth for pipeline API contract
- Performance: Shared state manager reduces memory overhead
"""

import asyncio
from typing import Optional, List
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from fastapi.responses import JSONResponse

from ..models.pipeline_models import (
    PipelineExecuteRequest,
    PipelineExecuteResponse,
    PipelineStatusResponse,
    PipelineHistoryResponse
)
from ..models.response_models import SuccessResponse, ErrorResponse

from core.config_loader import load_pipeline_config, load_tools_config
from pipeline.graph_builder import PipelineGraph
from pipeline.state_manager import StateManager
from core.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(
    prefix="/pipeline",
    tags=["pipeline"],
    responses={
        500: {"model": ErrorResponse, "description": "Internal server error"},
        503: {"model": ErrorResponse, "description": "Service unavailable"}
    }
)

# Shared state manager for all pipeline operations
# Reduces memory overhead vs. creating new instances per request
state_manager = StateManager()


# ============================================================================
# SECTION 1: Pipeline Execution (from pipeline_router.py)
# ============================================================================

@router.post("/execute", response_model=PipelineExecuteResponse)
async def execute_pipeline(
    request: PipelineExecuteRequest,
    background_tasks: BackgroundTasks
):
    """
    Execute RAG pipeline with provided files.
    
    **Original:** pipeline_router.py - POST /pipeline/execute
    
    Features:
    - Async execution with background task support
    - Circuit breaker integration for node failures
    - LangGraph orchestration with state management
    - Tool-agnostic execution (config-driven tool selection)
    
    Args:
        request: Pipeline execution request with files and optional config
        background_tasks: FastAPI background tasks for async processing
        
    Returns:
        PipelineExecuteResponse with run_id and initial status
    """
    try:
        # Load configurations
        pipeline_config = load_pipeline_config()
        tools_config = load_tools_config()
        
        # Override config if provided in request
        if request.config:
            pipeline_config.update(request.config)
        
        # Validate input files
        if not request.files:
            raise HTTPException(status_code=422, detail="No files provided")
        
        # Create pipeline graph with circuit breaker
        pipeline_graph = PipelineGraph(
            config=pipeline_config,
            tools_config=tools_config,
            state_manager=state_manager
        )
        
        # Generate unique run ID
        run_id = state_manager.create_run()
        
        # Execute pipeline asynchronously in background
        background_tasks.add_task(
            _execute_pipeline_background,
            pipeline_graph,
            request.files,
            run_id
        )
        
        logger.info(f"[Pipeline] Started execution - Run ID: {run_id}")
        
        return PipelineExecuteResponse(
            run_id=run_id,
            status="running",
            started_at=state_manager.get_run_start_time(run_id)
        )
        
    except Exception as e:
        logger.error(f"[Pipeline] Execution failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Pipeline execution failed: {str(e)}")


async def _execute_pipeline_background(
    pipeline_graph: PipelineGraph,
    files: List[str],
    run_id: str
):
    """
    Background task for pipeline execution.
    Runs async pipeline with error handling and state updates.
    """
    try:
        # Execute pipeline through LangGraph
        results = await pipeline_graph.run_async(files)
        
        # Update state with results
        state_manager.complete_run(run_id, results, success=True)
        
        logger.info(f"[Pipeline] Completed successfully - Run ID: {run_id}")
        
    except Exception as e:
        # Record failure with circuit breaker info
        error_details = {
            "error": str(e),
            "circuit_breaker_failures": pipeline_graph.circuit_breaker.failures
        }
        state_manager.complete_run(run_id, error_details, success=False)
        
        logger.error(f"[Pipeline] Failed - Run ID: {run_id}, Error: {str(e)}")


@router.post("/test", response_model=PipelineExecuteResponse)
async def test_pipeline(request: PipelineExecuteRequest):
    """
    Test pipeline execution without persisting results.
    
    **Original:** pipeline_router.py - POST /pipeline/test
    
    Useful for:
    - Development/debugging
    - Config validation
    - Tool selection testing
    - Dry-run before production execution
    """
    try:
        # Similar to execute but with test flag
        pipeline_config = load_pipeline_config()
        pipeline_config["test_mode"] = True  # Disable persistence
        
        pipeline_graph = PipelineGraph(
            config=pipeline_config,
            tools_config=load_tools_config(),
            state_manager=state_manager
        )
        
        run_id = f"test_{state_manager.create_run()}"
        
        # Execute synchronously for immediate feedback
        results = await pipeline_graph.run_async(request.files)
        
        return PipelineExecuteResponse(
            run_id=run_id,
            status="completed",
            results=[{"test": True, "data": results}],
            started_at=state_manager.get_run_start_time(run_id),
            completed_at=state_manager.get_current_time()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Test pipeline failed: {str(e)}")


# ============================================================================
# SECTION 2: Pipeline Status & Monitoring (from status_router.py)
# ============================================================================

@router.get("/status", response_model=PipelineStatusResponse)
async def get_pipeline_status(run_id: Optional[str] = None):
    """
    Get current pipeline status and node health.
    
    **Original:** status_router.py - GET /status
    **Merged with:** Circuit breaker status from monitoring
    
    Returns:
    - Current/latest run status
    - Node health per circuit breaker
    - Active errors and warnings
    """
    try:
        # Get latest run if no run_id provided
        if not run_id:
            run_id = state_manager.get_latest_run_id()
            
        if not run_id:
            return PipelineStatusResponse(
                run_id="none",
                current_node="idle",
                status="idle",
                node_health={}
            )
        
        # Get run state
        run_state = state_manager.get_run_state(run_id)
        
        # Get circuit breaker status
        pipeline_graph = state_manager.get_pipeline_graph(run_id)
        circuit_status = {}
        
        if pipeline_graph:
            circuit_status = {
                node: {
                    "status": "healthy" if not pipeline_graph.circuit_breaker.node_states.get(node) else "break",
                    "error_count": len([f for f in pipeline_graph.circuit_breaker.failures if f["node"] == node])
                }
                for node in ["ingestion", "preprocessing", "chunking", "embedding", "vectordb_upsert"]
            }
        
        return PipelineStatusResponse(
            run_id=run_id,
            current_node=run_state.get("current_node", "unknown"),
            status=run_state.get("status", "unknown"),
            errors=run_state.get("errors", []),
            node_health=circuit_status
        )
        
    except Exception as e:
        logger.error(f"[Pipeline Status] Failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Status retrieval failed: {str(e)}")


@router.get("/history", response_model=PipelineHistoryResponse)
async def get_pipeline_history(limit: int = 10):
    """
    Get pipeline execution history.
    
    **Original:** status_router.py - GET /history
    
    Returns recent pipeline runs with summary metrics.
    """
    try:
        history = state_manager.get_run_history(limit=limit)
        
        return PipelineHistoryResponse(
            count=len(history),
            entries=history
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"History retrieval failed: {str(e)}")


@router.get("/health")
async def pipeline_health_check():
    """
    Quick health check for Kubernetes/monitoring.
    
    **Original:** status_router.py - GET /health
    
    Returns 200 if pipeline service is responsive.
    """
    return {"status": "healthy", "service": "rag-pipeline"}
