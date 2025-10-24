# Track monitoring resource usage
"""
Monitor monitoring systems' own resource usage
"""
import psutil
from typing import Dict

class ResourceMonitor:
    def __init__(self):
        self.process = psutil.Process()

    def get_monitoring_overhead(self) -> Dict:
        """Get resource usage of monitoring itself"""
        return {
            "cpu_percent": self.process.cpu_percent(interval=0.1),
            "memory_mb": self.process.memory_info().rss / 1024 / 1024,
            "open_files": len(self.process.open_files()),
            "threads": self.process.num_threads()
        }

    def is_monitoring_heavy(self) -> bool:
        """Check if monitoring is consuming too much resources"""
        overhead = self.get_monitoring_overhead()
        if overhead["cpu_percent"] > 10 or overhead["memory_mb"] > 500:
            print("[ResourceMonitor] Monitoring overhead is high, consider optimization")
            return True
        return False

# [PRODUCTION]: Add automatic tuning, alert on high overhead
