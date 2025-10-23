"""
main.py >>> FastAPI app with async lifespan
-------
Development FastAPI application entrypoint - exposes a basic endpoint for pipeline execution.
[DEPLOYMENT]: Add authentication, health checks, monitoring middleware, and error handling.
[PRODUCTION]: Secure endpoints, add OpenAPI docs, integrate logging.
"""

from fastapi import FastAPI, Request, HTTPException
from .routers.pipeline_router import router as pipeline_router

app = FastAPI(title="RAG Admin Pipeline API", version="0.1.0", debug=True)

# [DEPLOYMENT]: Add lifespan handler for background jobs.

app.include_router(pipeline_router, prefix="/pipeline")

# [PRODUCTION]: Add /health, /metrics endpoint, configure CORS, HTTPS redirects.
