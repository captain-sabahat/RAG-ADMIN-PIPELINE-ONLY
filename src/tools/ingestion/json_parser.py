"""
json_parser.py >>> Standard JSON / JSON-LD (async)
--------------
Parses and validates JSON files for ingestion.
[DEPLOYMENT]: Add streaming large-JSON, error recovery.
[PRODUCTION]: Validate JSON schema before proceeding.
"""
from ..base_tool import BaseTool
import json

class JsonParser(BaseTool):
    def parse(self, file_path):
        with open(file_path, "r") as f:
            data = json.load(f)
        return data
