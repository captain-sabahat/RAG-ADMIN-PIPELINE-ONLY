"""
logger.py >>> Structured async logging
---------
Development logger: simple stdout print.
[DEPLOYMENT]: Use structlog/loguru, integrate with monitoring.
[PRODUCTION]: Log to files, rotate, add trace IDs.
"""
def log(msg: str):
    print(f"[LOG] {msg}")
