# Export dashboards as JSON
"""
Netdata Dashboard Exporter - Export Dashboards as JSON
-------------------------------------------------------
Exports Netdata dashboards for backup/sharing.
"""
import requests
import json
from pathlib import Path

class DashboardExporter:
    def __init__(self, netdata_url: str = "http://localhost:19999"):
        self.url = netdata_url

    def export_dashboard(self, output_path: str = "netdata_dashboard.json"):
        """Export current dashboard configuration"""
        try:
            resp = requests.get(f"{self.url}/api/v1/info")
            resp.raise_for_status()
            data = resp.json()
            
            with open(output_path, "w") as f:
                json.dump(data, f, indent=2)
            
            print(f"[Netdata] Exported dashboard to {output_path}")
            return output_path
        except Exception as e:
            print(f"[Netdata] Export failed: {e}")
            return None

    def export_charts(self, output_dir: str = "netdata_charts"):
        """Export all chart definitions"""
        try:
            resp = requests.get(f"{self.url}/api/v1/charts")
            resp.raise_for_status()
            charts = resp.json()
            
            Path(output_dir).mkdir(exist_ok=True)
            
            for chart_name, chart_data in charts.get("charts", {}).items():
                filename = f"{output_dir}/{chart_name.replace('/', '_')}.json"
                with open(filename, "w") as f:
                    json.dump(chart_data, f, indent=2)
            
            print(f"[Netdata] Exported {len(charts.get('charts', {}))} charts to {output_dir}")
        except Exception as e:
            print(f"[Netdata] Chart export failed: {e}")

# [PRODUCTION]: Add import functionality, versioning
