# Netdata agent configuration
"""
Netdata agent configuration generator
"""
import os
from pathlib import Path

def configure_netdata_agent(node_name: str = "rag-pipeline"):
    """Generate netdata.conf for pipeline monitoring"""
    config = f"""
[global]
    hostname = {node_name}
    update every = 1
    memory mode = dbengine
    
[plugins]
    python.d = yes
    go.d = yes
    
[health]
    enabled = yes
    """
    
    config_path = Path("/etc/netdata/netdata.conf")
    if os.access(config_path.parent, os.W_OK):
        with open(config_path, "w") as f:
            f.write(config)
        print(f"[Netdata] Config written to {config_path}")
    else:
        print("[Netdata] No write access, using default config")

# [DEPLOYMENT]: Add custom metrics, alert thresholds
