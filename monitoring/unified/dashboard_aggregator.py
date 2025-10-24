# Aggregate all monitoring data
"""
Unified dashboard data aggregation
"""
import asyncio
from typing import Dict, Any

class DashboardAggregator:
    def __init__(self, vm_client, netdata_client, langfuse_tracer):
        self.vm = vm_client
        self.netdata = netdata_client
        self.langfuse = langfuse_tracer

    async def aggregate_all(self) -> Dict[str, Any]:
        """Aggregate metrics from all monitoring sources"""
        tasks = [
            self._get_vm_metrics(),
            self._get_netdata_health(),
            self._get_langfuse_traces()
        ]
        vm_data, netdata_data, langfuse_data = await asyncio.gather(*tasks)
        
        return {
            "victoria_metrics": vm_data,
            "netdata": netdata_data,
            "langfuse": langfuse_data,
            "aggregated_at": asyncio.get_event_loop().time()
        }

    async def _get_vm_metrics(self) -> Dict:
        try:
            return await self.vm.query("node_status")
        except:
            return {}

    async def _get_netdata_health(self) -> Dict:
        return self.netdata.get_node_health()

    async def _get_langfuse_traces(self) -> Dict:
        return {"traces_enabled": self.langfuse.enabled}

# [PRODUCTION]: Add real-time WebSocket streaming
