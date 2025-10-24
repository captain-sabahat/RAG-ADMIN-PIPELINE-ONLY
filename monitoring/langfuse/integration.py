# LangChain/LlamaIndex integration
"""
LangChain/LlamaIndex integration for automatic tracing
"""
from typing import Optional

def integrate_langfuse(langchain_enabled: bool = True):
    """Auto-instrument LangChain with Langfuse callbacks"""
    if not langchain_enabled:
        return None
    
    try:
        from langfuse.callback import CallbackHandler
        handler = CallbackHandler()
        return handler
    except ImportError:
        print("[Langfuse] Integration failed - library not installed")
        return None

# [PRODUCTION]: Add conditional sampling, privacy filters
