"""
factory.py
----------
Central registry and instantiation logic for swappable tools in all pipeline stages.
Tools are located by name, type, and config, allowing easy swapping via config.

[DEPLOYMENT COMMENT]: Add lazy loading/caching for performance.
[TESTING COMMENT]: Mock this for swapping test tools.
[PRODUCTION COMMENT]: Validate tool health/status before use.
"""
from .config_adapter import get_tool_config
from .ingestion.pdf_parser import PdfParser
from .ingestion.image_parser import ImageParser
from .ingestion.json_parser import JsonParser
from .ingestion.web_scraper import WebScraper
from .preprocessing.text_cleaner import TextCleaner
from .preprocessing.normalizer import Normalizer
from .preprocessing.validator import Validator
from .chunking.recursive_chunker import RecursiveChunker
from .chunking.semantic_chunker import SemanticChunker
from .chunking.token_chunker import TokenChunker
from .embeddings.openai_embeddings import OpenAIEmbedder
from .embeddings.huggingface_embeddings import HFEmbedder
from .vectordb.qdrant_client import QdrantClient
from .vectordb.pinecone_client import PineconeClient

TOOL_MAP = {
    # Ingestion tools
    ("ingestion", "pdf_parser"): PdfParser,
    ("ingestion", "image_parser"): ImageParser,
    ("ingestion", "json_parser"): JsonParser,
    ("ingestion", "web_scraper"): WebScraper,
    # Preprocessing tools
    ("preprocessing", "text_cleaner"): TextCleaner,
    ("preprocessing", "normalizer"): Normalizer,
    ("preprocessing", "validator"): Validator,
    # Chunkers
    ("chunking", "recursive_chunker"): RecursiveChunker,
    ("chunking", "semantic_chunker"): SemanticChunker,
    ("chunking", "token_chunker"): TokenChunker,
    # Embeddings
    ("embeddings", "openai"): OpenAIEmbedder,
    ("embeddings", "huggingface"): HFEmbedder,
    # Vector DB
    ("vectordb", "qdrant"): QdrantClient,
    ("vectordb", "pinecone"): PineconeClient,
}

def get_tool(stage, name, config):
    """
    Create a new tool instance based on stage ('ingestion', 'embeddings', etc.), name, and config.

    [DEPLOYMENT]: Add error handling and support for dynamic imports/plugins.
    """
    TOOL_KEY = (stage, name)
    ToolClass = TOOL_MAP.get(TOOL_KEY)
    # [DEPLOYMENT]: Raise on unknown tool, log error for missing config.
    if not ToolClass:
        raise ValueError(f"No tool found for {stage}:{name}")
    tool_config = get_tool_config(stage, name, config)
    return ToolClass(tool_config)

# [TESTING]: Patch TOOL_MAP for test swaps.
