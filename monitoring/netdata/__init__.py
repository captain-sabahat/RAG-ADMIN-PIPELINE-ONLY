# Netdata (Grafana replacement)
"""
Netdata Integration - Real-time Monitoring ($49/month → $0)
------------------------------------------------------------
100MB RAM per agent, 1-second granularity, zero-config.
"""
from .agent_config import configure_netdata_agent
from .health_checks import NetdataHealthChecker

__all__ = ["configure_netdata_agent", "NetdataHealthChecker"]
