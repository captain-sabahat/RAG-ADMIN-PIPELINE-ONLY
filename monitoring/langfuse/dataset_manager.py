# Test dataset management
"""
Langfuse Dataset Manager - Test Dataset Management
---------------------------------------------------
Manages test datasets for LLM evaluation and prompt testing.
"""
import asyncio
from typing import List, Dict, Any
import json

class DatasetManager:
    def __init__(self, langfuse_client):
        self.client = langfuse_client
        self.datasets = {}

    async def create_dataset_async(self, name: str, items: List[Dict[str, Any]]) -> str:
        """Create a test dataset asynchronously"""
        dataset = {
            "name": name,
            "items": items,
            "created_at": asyncio.get_event_loop().time()
        }
        self.datasets[name] = dataset
        
        # [PRODUCTION]: Persist to Langfuse API
        print(f"[Langfuse] Created dataset '{name}' with {len(items)} items")
        return name

    async def add_items_async(self, dataset_name: str, items: List[Dict[str, Any]]):
        """Add items to existing dataset"""
        if dataset_name not in self.datasets:
            raise ValueError(f"Dataset '{dataset_name}' not found")
        
        self.datasets[dataset_name]["items"].extend(items)
        print(f"[Langfuse] Added {len(items)} items to '{dataset_name}'")

    async def get_dataset_async(self, name: str) -> Dict:
        """Retrieve dataset by name"""
        return self.datasets.get(name, {})

    async def export_dataset_async(self, name: str, file_path: str):
        """Export dataset to JSON file"""
        dataset = await self.get_dataset_async(name)
        with open(file_path, "w") as f:
            json.dump(dataset, f, indent=2)
        print(f"[Langfuse] Exported dataset '{name}' to {file_path}")

    def list_datasets(self) -> List[str]:
        """List all available datasets"""
        return list(self.datasets.keys())

# [PRODUCTION]: Integrate with Langfuse API for persistent storage
# [TESTING]: Add dataset versioning, validation schemas
