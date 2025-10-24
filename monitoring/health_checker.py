# Async health checks
"""
Health checks for all monitoring services
"""
import asyncio
from typing import Dict

class HealthChecker:
    def __init__(self, vm_client, netdata_client):
        self.vm = vm_client
        self.netdata = netdata_client
        self.health_status = {}

    async def check_all_async(self) -> Dict[str, str]:
        """Check health of all monitoring systems"""
        tasks = [
            self._check_vm(),
            self._check_netdata(),
            self._check_resources()
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        self.health_status = {
            "victoria_metrics": str(results[0]),
            "netdata": str(results[1]),
            "resources": str(results[2])
        }
        return self.health_status

    async def _check_vm(self) -> str:
        try:
            result = await self.vm.query("up")
            return "ok" if result else "degraded"
        except:
            return "down"

    async def _check_netdata(self) -> str:
        try:
            result = self.netdata.get_node_health()
            return "ok" if result else "degraded"
        except:
            return "down"

    async def _check_resources(self) -> str:
        # [PRODUCTION]: Check available resources
        return "ok"

# [PRODUCTION]: Periodic health checks with alerting
