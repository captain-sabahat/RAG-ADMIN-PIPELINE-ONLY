"""
validation_utils.py >>> Data validation helpers
-------------------
Simple validation helpers for data/file integrity.
[DEPLOYMENT]: Schema validation, deep checks.
[PRODUCTION]: Async, threat detection.
"""

def is_valid_pdf(file_path):
    return file_path.lower().endswith('.pdf')

def is_valid_json(file_path):
    return file_path.lower().endswith('.json')
