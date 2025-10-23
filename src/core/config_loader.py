"""
config_loader.py >>> Async config loading with caching
----------------
Loads YAML configuration for pipeline and tools.
[DEPLOYMENT]: Add support for environment overlays, error checking.
[PRODUCTION]: Secure config loading, reload/watch file changes.
"""
import yaml

def load_pipeline_config(path="config/pipeline_config.yaml"):
    with open(path, "r") as f:
        return yaml.safe_load(f)

def load_tools_config(path="config/tools_config.yaml"):
    with open(path, "r") as f:
        return yaml.safe_load(f)
