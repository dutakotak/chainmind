"""Base Agent — Foundation for all AI agents"""

import asyncio
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, Optional


class BaseAgent(ABC):
    """Base class for all ChainMind agents"""
    
    def __init__(self, name: str, model: str, provider: str):
        self.name = name
        self.model = model
        self.provider = provider
        self.status = "idle"
        self.tasks_completed = 0
        self.tokens_used = 0
        self.errors = 0
        self.last_active = None
    
    @abstractmethod
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process input and return result"""
        pass
    
    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Run the agent with error handling"""
        self.status = "running"
        self.last_active = datetime.now()
        
        try:
            result = await self.process(input_data)
            self.tasks_completed += 1
            self.status = "idle"
            return {
                "agent": self.name,
                "model": self.model,
                "status": "success",
                "result": result,
                "timestamp": datetime.now().isoformat(),
            }
        except Exception as e:
            self.errors += 1
            self.status = "error"
            return {
                "agent": self.name,
                "model": self.model,
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat(),
            }
    
    def get_status(self) -> Dict[str, Any]:
        """Get agent status"""
        return {
            "name": self.name,
            "model": self.model,
            "provider": self.provider,
            "status": self.status,
            "tasks_completed": self.tasks_completed,
            "tokens_used": self.tokens_used,
            "errors": self.errors,
            "last_active": self.last_active.isoformat() if self.last_active else None,
        }
