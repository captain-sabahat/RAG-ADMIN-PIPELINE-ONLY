# Health monitoring setups
"""
Netdata health monitoring integration
"""
import requests
from typing import Dict

class NetdataHealthChecker:
    def __init__(self, netdata_url: str = "http://localhost:19999"):
        self.url = netdata_url

    def get_node_health(self) -> Dict:
        """Fetch health status from Netdata API"""
        try:
            resp = requests.get(f"{self.url}/api/v1/alarms")
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            return {"error": str(e)}

# [PRODUCTION]: Add async checks, aggregation across nodes
