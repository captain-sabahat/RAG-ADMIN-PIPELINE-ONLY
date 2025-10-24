# Async Langfuse tracing
"""
Async Langfuse tracer for LLM observability
"""
import asyncio
from typing import Optional, Dict, Any
import os

class LangfuseTracer:
    def __init__(self, public_key: str = None, secret_key: str = None):
        self.public_key = public_key or os.getenv("LANGFUSE_PUBLIC_KEY")
        self.secret_key = secret_key or os.getenv("LANGFUSE_SECRET_KEY")
        self.enabled = bool(self.public_key and self.secret_key)
        
        if self.enabled:
            try:
                from langfuse import Langfuse
                self.client = Langfuse(public_key=self.public_key, secret_key=self.secret_key)
            except ImportError:
                self.enabled = False
                print("[Langfuse] Not installed, tracing disabled")

    async def trace_async(self, name: str, metadata: Dict[str, Any] = None):
        """Async context manager for tracing operations"""
        if not self.enabled:
            return self._noop_context()
        
        trace = self.client.trace(name=name, metadata=metadata or {})
        return trace

    def _noop_context(self):
        """No-op context for when Langfuse is disabled"""
        class NoOp:
            async def __aenter__(self): return self
            async def __aexit__(self, *args): pass
        return NoOp()

# [PRODUCTION]: Add error handling, retry logic, batch flushing
