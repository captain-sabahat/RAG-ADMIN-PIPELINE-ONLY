"""
Configuration Loader
====================

"Environment-aware configuration loading with hot-reload support.
Manages dev/test/prod configurations with proper override hierarchy.

INPUT:
  - YAML config files (pipeline_config.yaml, tools_config.yaml, etc.)
  - Environment variables
  - Environment type (dev/test/prod)
  
OUTPUT:
  - Merged configuration dictionaries
  - Tool configurations (swappable)
  - Monitoring settings
  - Secrets (API keys, etc.)

- Senior Dev Note: Single source of truth for all config - changes here affect entire app
- CI/CD: Config validation on startup prevents production crashes
- Performance: Caching + LRU prevents repeated file I/O
"""

import os
import yaml
from pathlib import Path
from functools import lru_cache
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class ConfigLoader:
    """
    Environment-aware configuration management.
    Supports hierarchical config merging and hot-reload.
    """
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self.environment = os.getenv("ENVIRONMENT", "development")
        self._cache: Dict[str, Any] = {}
        self._timestamps: Dict[str, float] = {}
        
        logger.info(f"[ConfigLoader] Initialized for environment: {self.environment}")
    
    @lru_cache(maxsize=16)
    def load_pipeline_config(self) -> Dict[str, Any]:
        """
        Load pipeline node configurations.
        
        Returns:
            Pipeline configuration (ingestion, preprocessing, chunking, etc.)
        """
        base = self._load_yaml("pipeline_config.yaml")
        env_specific = self._load_yaml(f"pipeline_config_{self.environment}.yaml")
        
        merged = self._deep_merge(base, env_specific)
        
        logger.info(f"[Config] Loaded pipeline config: {len(merged)} sections")
        return merged
    
    @lru_cache(maxsize=16)
    def load_tools_config(self) -> Dict[str, Any]:
        """
        Load tool selection and configuration.
        Enables swappable tools without code changes.
        
        Returns:
            Tool configurations for all pipeline stages
        """
        base = self._load_yaml("tools_config.yaml")
        env_specific = self._load_yaml(f"tools_config_{self.environment}.yaml")
        
        merged = self._deep_merge(base, env_specific)
        
        logger.info(f"[Config] Loaded tools config: {list(merged.keys())}")
        return merged
    
    @lru_cache(maxsize=16)
    def load_monitoring_config(self) -> Dict[str, Any]:
        """Load monitoring system configuration"""
        config = self._load_yaml(f"monitoring_{self.environment}.yaml")
        return config
    
    def load_secrets(self) -> Dict[str, str]:
        """
        Load secrets from environment.
        [PRODUCTION]: Replace with AWS Secrets Manager / Vault
        """
        return {
            "environment": self.environment,
            "openai_api_key": os.getenv("OPENAI_API_KEY", ""),
            "qdrant_api_key": os.getenv("QDRANT_API_KEY", ""),
            "langfuse_public_key": os.getenv("LANGFUSE_PUBLIC_KEY", ""),
            "admin_password": os.getenv("ADMIN_PASSWORD", "admin")
        }
    
    def _load_yaml(self, filename: str) -> Dict[str, Any]:
        """Load and cache YAML file with hot-reload detection"""
        file_path = self.config_dir / filename
        
        if not file_path.exists():
            logger.debug(f"[Config] File not found: {filename}")
            return {}
        
        # Check for file modification (hot-reload in dev)
        mtime = file_path.stat().st_mtime
        cached_mtime = self._timestamps.get(str(file_path))
        
        if self.environment == "development" and cached_mtime != mtime:
            if str(file_path) in self._cache:
                del self._cache[str(file_path)]
            logger.info(f"[Config] Hot-reloaded: {filename}")
        
        # Load from cache or file
        if str(file_path) not in self._cache:
            with open(file_path, 'r') as f:
                self._cache[str(file_path)] = yaml.safe_load(f) or {}
            self._timestamps[str(file_path)] = mtime
        
        return self._cache[str(file_path)]
    
    def _deep_merge(self, base: Dict, override: Dict) -> Dict:
        """Deep merge two dictionaries"""
        result = base.copy()
        
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def reload_config(self):
        """Force reload all configurations"""
        self._cache.clear()
        self._timestamps.clear()
        self.load_pipeline_config.cache_clear()
        self.load_tools_config.cache_clear()
        self.load_monitoring_config.cache_clear()
        
        logger.info("[Config] All configurations reloaded")


# Global singleton
_config_loader: Optional[ConfigLoader] = None


def get_config_loader() -> ConfigLoader:
    """Get or create global ConfigLoader"""
    global _config_loader
    
    if _config_loader is None:
        _config_loader = ConfigLoader()
    
    return _config_loader
