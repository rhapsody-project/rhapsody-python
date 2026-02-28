"""
Event Subscriber Interface for the Rhapsody Signal framework.

This module defines the interface that event subscribers must implement.
Event subscribers are classes that listen to specific events.
"""

from abc import ABC, abstractmethod
from typing import Any, Callable, Dict, Type

from .event import Event


class EventSubscriberInterface(ABC):
    """
    Interface for event subscribers.
    
    Event subscribers are classes that implement this interface and define
    which events they want to listen to. They provide a clean way to
    organize event handling logic.
    
    Example:
        class UserNotificationSubscriber(EventSubscriberInterface):
            def get_subscribed_events(self) -> dict:
                return {
                    UserCreatedEvent: [self.on_user_created],
                    UserDeletedEvent: [self.on_user_deleted]
                }
            
            def on_user_created(self, event: UserCreatedEvent):
                # Handle user created event
                pass
            
            def on_user_deleted(self, event: UserDeletedEvent):
                # Handle user deleted event
                pass
    """
    
    @abstractmethod
    def get_subscribed_events(self) -> Dict[Type[Event], list[Callable[[Event], Any]]]:
        """
        Get the events this subscriber is interested in.
        
        Returns:
            A dictionary mapping event classes to lists of listener methods.
            Each listener method should take an Event instance as its only parameter.
            
        Example:
            return {
                UserCreatedEvent: [self.on_user_created],
                OrderShippedEvent: [self.send_notification, self.update_inventory]
            }
        """
        pass
