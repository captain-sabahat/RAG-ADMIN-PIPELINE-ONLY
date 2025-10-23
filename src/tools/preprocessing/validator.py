"""
validator.py >>> Async data quality validation
------------
Simple presence/length validation for preprocessed data.
[DEPLOYMENT]: Add schema-driven checks.
[PRODUCTION]: Track/alert low-quality examples.
"""
from ..base_tool import BaseTool

class Validator(BaseTool):
    def validate(self, text):
        return isinstance(text, str) and len(text) > 0
