# Token usage tracking
"""
Token usage and cost tracking for embeddings/LLMs
"""
import asyncio
from typing import Dict

class TokenCounter:
    def __init__(self):
        self.counts = {"input": 0, "output": 0, "total": 0}
        self.cost_usd = 0.0

    async def track_async(self, input_tokens: int, output_tokens: int, cost_per_1k: float):
        """Async token tracking with cost calculation"""
        self.counts["input"] += input_tokens
        self.counts["output"] += output_tokens
        self.counts["total"] += (input_tokens + output_tokens)
        self.cost_usd += ((input_tokens + output_tokens) / 1000) * cost_per_1k

    def get_metrics(self) -> Dict:
        return {**self.counts, "cost_usd": self.cost_usd}

# [DEPLOYMENT]: Persist to Redis/DB for multi-instance aggregation
