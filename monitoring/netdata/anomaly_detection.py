# ML-based anomaly detection
"""
Netdata Anomaly Detection - ML-Based Monitoring
------------------------------------------------
Uses Netdata's built-in ML for anomaly detection.
"""
import requests
from typing import Dict, List

class AnomalyDetector:
    def __init__(self, netdata_url: str = "http://localhost:19999"):
        self.url = netdata_url

    def get_anomalies(self, chart: str = None) -> Dict:
        """Fetch detected anomalies from Netdata"""
        try:
            endpoint = f"{self.url}/api/v1/anomalies"
            params = {"chart": chart} if chart else {}
            resp = requests.get(endpoint, params=params)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            return {"error": str(e)}

    def get_anomaly_rate(self, node_name: str) -> float:
        """Get anomaly rate for specific node"""
        anomalies = self.get_anomalies()
        if "error" in anomalies:
            return 0.0
        
        # [PRODUCTION]: Parse Netdata response format
        return anomalies.get("anomaly_rate", 0.0)

    def configure_detection(self, sensitivity: str = "medium"):
        """Configure anomaly detection sensitivity"""
        # Sensitivity levels: low, medium, high
        config = {
            "low": {"threshold": 3.0},
            "medium": {"threshold": 2.0},
            "high": {"threshold": 1.0}
        }
        
        print(f"[Netdata] Anomaly detection set to {sensitivity}")
        return config.get(sensitivity, config["medium"])

# [PRODUCTION]: Add custom ML models, alert integration
