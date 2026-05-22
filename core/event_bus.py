"""Event Bus — Pub/Sub system for inter-agent communication"""

import asyncio
from typing import Callable, Dict, List, Any
from datetime import datetime
from collections import defaultdict


class EventBus:
    """Simple async event bus for agent communication"""
    
    def __init__(self):
        self._handlers: Dict[str, List[Callable]] = defaultdict(list)
        self._history: List[dict] = []
        self._max_history = 1000
    
    def subscribe(self, event_type: str, handler: Callable):
        """Subscribe to an event type"""
        self._handlers[event_type].append(handler)
    
    def unsubscribe(self, event_type: str, handler: Callable):
        """Unsubscribe from an event type"""
        if handler in self._handlers[event_type]:
            self._handlers[event_type].remove(handler)
    
    async def publish(self, event_type: str, data: Any = None):
        """Publish an event"""
        event = {
            "type": event_type,
            "data": data,
            "timestamp": datetime.now().isoformat(),
        }
        
        # Store in history
        self._history.append(event)
        if len(self._history) > self._max_history:
            self._history = self._history[-self._max_history:]
        
        # Notify handlers
        for handler in self._handlers.get(event_type, []):
            try:
                if asyncio.iscoroutinefunction(handler):
                    await handler(event)
                else:
                    handler(event)
            except Exception as e:
                print(f"EventBus error in handler for {event_type}: {e}")
    
    def get_history(self, event_type: str = None, limit: int = 100) -> List[dict]:
        """Get event history"""
        events = self._history
        if event_type:
            events = [e for e in events if e["type"] == event_type]
        return events[-limit:]
    
    def clear_history(self):
        """Clear event history"""
        self._history.clear()
