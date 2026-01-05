from typing import Callable, Dict, List, Any
from .logger import logger

class EventBus:
    """
    A simple observer pattern implementation for decoupling modules.
    Modules can subscribe to events and publish events.
    """
    def __init__(self):
        self._subscribers: Dict[str, List[Callable]] = {}

    def subscribe(self, event_type: str, handler: Callable):
        """Registers a handler for a specific event type."""
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(handler)
        logger.debug(f"Subscribed to {event_type}: {handler.__name__}")

    def publish(self, event_type: str, data: Any = None):
        """Notifies all subscribers of an event."""
        if event_type in self._subscribers:
            for handler in self._subscribers[event_type]:
                try:
                    handler(data)
                except Exception as e:
                    logger.error(f"Error handling event {event_type} in {handler.__name__}: {e}")

# Global event bus
event_bus = EventBus()
