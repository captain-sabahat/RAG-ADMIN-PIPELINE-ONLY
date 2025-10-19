"""
ingestion_node.py
-----------------
Handles ingestion of raw files (PDF, image, JSON, web, etc).
Uses selected tool(s) as configured. Converts files to normalized data blobs.

[DEPLOYMENT COMMENT]: Add support for more input sources and async ingestion.
[PRODUCTION COMMENT]: Log input/output hashes for traceability.
"""
from ...tools.factory import get_tool

class IngestionNode:
    def __init__(self, config):
        self.file_handlers = {
            "pdf": get_tool("ingestion", "pdf_parser", config),
            "image": get_tool("ingestion", "image_parser", config),
            "json": get_tool("ingestion", "json_parser", config),
            "web": get_tool("ingestion", "web_scraper", config)
        }
        # [DEPLOYMENT COMMENT]: Make file_type detection more robust.

    def run(self, files):
        results = []
        for file in files:
            file_type = self._detect_file_type(file)
            handler = self.file_handlers.get(file_type)
            if not handler:
                raise ValueError(f"No handler for {file_type}")
            results.append(handler.parse(file))
        return results

    def _detect_file_type(self, file):
        # [DEPLOYMENT COMMENT]: Use a library to detect filetype by content.
        name = file if isinstance(file, str) else getattr(file, 'name', '')
        if name.lower().endswith('.pdf'):
            return "pdf"
        elif name.lower().endswith('.jpg') or name.lower().endswith('.jpeg') or name.lower().endswith('.png'):
            return "image"
        elif name.lower().endswith('.json'):
            return "json"
        elif name.startswith("http"):
            return "web"
        else:
            raise ValueError(f"Unknown file: {file}")

# [TESTING COMMENT]: Mock file objects for ingestion tests.
