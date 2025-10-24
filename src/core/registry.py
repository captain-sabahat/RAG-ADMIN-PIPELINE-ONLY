# Global component registry

"""
Tool Registry
=============

"Central registry for all pluggable tools.
Enables dynamic tool registration and lookup without hardcoding.

INPUT:
  - Tool class definitions
  - Tool metadata (name, type, version)
  
OUTPUT:
  - Tool instance creation
  - Tool lookup by name/type
  - Tool availability checking

- Senior Dev Note: This enables complete tool swappability - core to the plugin architecture
- CI/CD: Auto-register tools on import prevents manual registration errors
- Performance: Lazy loading of tools reduces startup time
"""

from typing import Dict, Type, Any, Optional, Callable
import logging

logger = logging.getLogger(__name__)


class ToolRegistry:
    """
    Central registry for all tools (embeddings, ingestion, etc.).
    Enables runtime tool selection via config.
    """
    
    def __init__(self):
        self._tools: Dict[str, Dict[str, Any]] = {}
        self._instances: Dict[str, Any] = {}  # Cache instances
    
    def register(
        self,
        tool_type: str,
        tool_name: str,
        tool_class: Type,
        metadata: Optional[Dict] = None
    ):
        """
        Register a tool in the registry.
        
        Args:
            tool_type: Category (embeddings, ingestion, etc.)
            tool_name: Unique tool name (openai, qdrant, etc.)
            tool_class: Tool class/factory
            metadata: Optional metadata (version, tags, etc.)
        """
        if tool_type not in self._tools:
            self._tools[tool_type] = {}
        
        self._tools[tool_type][tool_name] = {
            "class": tool_class,
            "metadata": metadata or {}
        }
        
        logger.info(f"[Registry] Registered tool: {tool_type}/{tool_name}")
    
    def get_tool(self, tool_type: str, tool_name: str, config: Dict) -> Any:
        """
        Get or create tool instance.
        
        Args:
            tool_type: Tool category
            tool_name: Specific tool name
            config: Configuration for tool
            
        Returns:
            Tool instance
        """
        # Check if already instantiated
        instance_key = f"{tool_type}:{tool_name}"
        if instance_key in self._instances:
            return self._instances[instance_key]
        
        # Check registry
        if tool_type not in self._tools or tool_name not in self._tools[tool_type]:
            raise ValueError(f"Tool not found: {tool_type}/{tool_name}")
        
        # Create instance
        tool_class = self._tools[tool_type][tool_name]["class"]
        instance = tool_class(config)
        
        # Cache instance
        self._instances[instance_key] = instance
        
        logger.info(f"[Registry] Created instance: {tool_type}/{tool_name}")
        
        return instance
    
    def list_tools(self, tool_type: str = None) -> Dict:
        """List available tools"""
        if tool_type:
            return self._tools.get(tool_type, {})
        return self._tools
    
    def clear_instances(self):
        """Clear cached instances (useful for testing)"""
        self._instances.clear()


# Global registry instance
_tool_registry: Optional[ToolRegistry] = None


def get_tool_registry() -> ToolRegistry:
    """Get or create global tool registry"""
    global _tool_registry
    
    if _tool_registry is None:
        _tool_registry = ToolRegistry()
    
    return _tool_registry
