# Prompt versioning
"""
Langfuse Prompt Manager - Prompt Versioning & Management
---------------------------------------------------------
Manages prompts with versioning and A/B testing.
"""
import asyncio
from typing import Dict, List, Optional
from datetime import datetime

class PromptManager:
    def __init__(self, langfuse_client):
        self.client = langfuse_client
        self.prompts: Dict[str, List[Dict]] = {}

    async def create_prompt_async(self, name: str, content: str, version: str = "v1") -> str:
        """Create a new prompt with versioning"""
        if name not in self.prompts:
            self.prompts[name] = []
        
        prompt = {
            "name": name,
            "content": content,
            "version": version,
            "created_at": datetime.now().isoformat(),
            "active": True
        }
        self.prompts[name].append(prompt)
        
        print(f"[Langfuse] Created prompt '{name}' version {version}")
        return f"{name}:{version}"

    async def get_prompt_async(self, name: str, version: Optional[str] = None) -> str:
        """Get prompt by name and optional version"""
        if name not in self.prompts:
            raise ValueError(f"Prompt '{name}' not found")
        
        prompts = self.prompts[name]
        
        if version:
            # Get specific version
            for p in prompts:
                if p["version"] == version:
                    return p["content"]
            raise ValueError(f"Version '{version}' not found")
        else:
            # Get latest active version
            active = [p for p in prompts if p["active"]]
            if not active:
                raise ValueError(f"No active version for '{name}'")
            return active[-1]["content"]

    async def update_prompt_async(self, name: str, content: str, new_version: str):
        """Update prompt with new version"""
        await self.create_prompt_async(name, content, new_version)

    async def deactivate_version_async(self, name: str, version: str):
        """Deactivate a specific prompt version"""
        if name not in self.prompts:
            return
        
        for p in self.prompts[name]:
            if p["version"] == version:
                p["active"] = False
                print(f"[Langfuse] Deactivated prompt '{name}' version {version}")

    def list_prompts(self) -> List[str]:
        """List all prompt names"""
        return list(self.prompts.keys())

    def get_versions(self, name: str) -> List[str]:
        """Get all versions of a prompt"""
        if name not in self.prompts:
            return []
        return [p["version"] for p in self.prompts[name]]

# [PRODUCTION]: Persist to Langfuse, add A/B testing, analytics
