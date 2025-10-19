"""
preprocessing_node.py
---------------------
Handles data cleaning, normalization, and validation on ingested data blobs.
Applies swappable preprocessing tools as defined in the configuration.

[DEPLOYMENT COMMENT]: Add parallel/async processing for large batches.
[PRODUCTION COMMENT]: Add metrics for data loss and cleaning statistics.
"""
from ...tools.factory import get_tool

class PreprocessingNode:
    def __init__(self, config):
        self.cleaner = get_tool("preprocessing", "text_cleaner", config)
        self.normalizer = get_tool("preprocessing", "normalizer", config)
        self.validator = get_tool("preprocessing", "validator", config)
        # [DEPLOYMENT COMMENT]: Support image, table, and semi-structured clean-up.

    def run(self, data_blobs):
        results = []
        for blob in data_blobs:
            cleaned = self.cleaner.clean(blob)
            normalized = self.normalizer.normalize(cleaned)
            if not self.validator.validate(normalized):
                # [PRODUCTION COMMENT]: Log/raise on failed validation, add to audit
                raise ValueError("Preprocessing validation failed.")
            results.append(normalized)
        return results

# [TESTING COMMENT]: Test data cleaning and minimal loss of important info.
