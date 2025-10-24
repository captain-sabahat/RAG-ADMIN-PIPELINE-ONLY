# VictoriaMetrics client wrapper
"""
VictoriaMetrics HTTP client wrapper
"""
import httpx
import json
from typing import List, Dict

class VictoriaMetricsClient:
    def __init__(self, host: str = "http://localhost:8428"):
        self.host = host
        self.client = httpx.AsyncClient(base_url=host)

    async def write_metrics(self, metrics: List[Dict]):
        """Write metrics to VictoriaMetrics"""
        try:
            # VictoriaMetrics expects Prometheus remote write format
            payload = self._format_prometheus(metrics)
            resp = await self.client.post("/write", content=payload)
            resp.raise_for_status()
            print(f"[VictoriaMetrics] Wrote {len(metrics)} metrics")
        except Exception as e:
            print(f"[VictoriaMetrics] Write failed: {e}")

    def _format_prometheus(self, metrics: List[Dict]) -> str:
        """Convert metrics to Prometheus format"""
        lines = []
        for m in metrics:
            labels = ",".join([f'{k}="{v}"' for k, v in m.get("labels", {}).items()])
            line = f'{m["name"]}{{{labels}}} {m["value"]} {int(m["timestamp"]*1000)}'
            lines.append(line)
        return "\n".join(lines)

    async def query(self, query: str):
        """Query metrics from VictoriaMetrics"""
        try:
            resp = await self.client.get(f"/api/v1/query", params={"query": query})
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            print(f"[VictoriaMetrics] Query failed: {e}")
            return {}

    async def close(self):
        await self.client.aclose()

# [DEPLOYMENT]: Add connection pooling, retry logic
