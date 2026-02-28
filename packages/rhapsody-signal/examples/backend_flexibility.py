#!/usr/bin/env python3
"""
Backend Flexibility Example for Rhapsody Signal.

This example demonstrates how to create custom backends and switch
between different event dispatching strategies.
"""

import time
import threading
from typing import Any, Callable, Dict, List, Type
from queue import Queue

from rhapsody_signal import (
    EventDispatcher, 
    Event, 
    EventSubscriberInterface,
    BackendInterface
)


class AsyncEvent(Event):
    """Event that can be processed asynchronously."""
    
    def __init__(self, name: str, data: dict = None):
        super().__init__(data or {})
        self.name = name
        self.processed_at = None


class AsyncBackend(BackendInterface):
    """
    Asynchronous backend that processes events in a separate thread.
    
    This backend demonstrates how you can create custom backends for
    different event processing strategies.
    """
    
    def __init__(self, max_workers: int = 2):
        """Initialize the async backend."""
        self._listeners: Dict[Type[Event], List[tuple[int, Callable[[Event], Any]]]] = {}
        self._event_queue = Queue()
        self._workers = []
        self._running = False
        self._max_workers = max_workers
        
        # Start worker threads
        self._start_workers()
    
    def _start_workers(self):
        """Start worker threads for processing events."""
        self._running = True
        
        for i in range(self._max_workers):
            worker = threading.Thread(target=self._worker_loop, name=f"AsyncWorker-{i}")
            worker.daemon = True
            worker.start()
            self._workers.append(worker)
    
    def _worker_loop(self):
        """Worker thread loop for processing events."""
        while self._running:
            try:
                # Get event from queue with timeout
                event = self._event_queue.get(timeout=1)
                if event is None:  # Shutdown signal
                    break
                
                # Process the event
                self._process_event(event)
                self._event_queue.task_done()
                
            except Exception as e:
                print(f"Error in worker thread: {e}")
                continue
    
    def _process_event(self, event: Event):
        """Process a single event."""
        event_class = type(event)
        
        if event_class not in self._listeners:
            return
        
        # Get listeners ordered by priority
        listeners = [lst for _, lst in sorted(self._listeners[event_class], reverse=True)]
        
        for listener in listeners:
            try:
                listener(event)
                
                if event.is_propagation_stopped():
                    break
                    
            except Exception as e:
                print(f"Error in async listener {listener.__name__}: {e}")
    
    def add_listener(
        self, 
        event_class: Type[Event], 
        listener: Callable[[Event], Any], 
        priority: int = 0
    ) -> None:
        """Add a listener for a specific event."""
        if not callable(listener):
            raise ValueError("Listener must be callable")
        
        if event_class not in self._listeners:
            self._listeners[event_class] = []
        
        self._listeners[event_class].append((priority, listener))
        self._listeners[event_class].sort(key=lambda x: x[0], reverse=True)
    
    def remove_listener(
        self, 
        event_class: Type[Event], 
        listener: Callable[[Event], Any]
    ) -> None:
        """Remove a listener for a specific event."""
        if event_class in self._listeners:
            self._listeners[event_class] = [
                (priority, lst) for priority, lst in self._listeners[event_class]
                if lst != listener
            ]
    
    def get_listeners(self, event_class: Type[Event]) -> List[Callable[[Event], Any]]:
        """Get all listeners for a specific event."""
        if event_class not in self._listeners:
            return []
        
        return [listener for _, listener in self._listeners[event_class]]
    
    def has_listeners(self, event_class: Type[Event]) -> bool:
        """Check if an event has any listeners."""
        return event_class in self._listeners and len(self._listeners[event_class]) > 0
    
    def dispatch(self, event: Event) -> Event:
        """
        Queue an event for asynchronous processing.
        
        This method returns immediately, and the event is processed
        by worker threads in the background.
        """
        if not isinstance(event, AsyncEvent):
            raise ValueError("AsyncBackend only supports AsyncEvent instances")
        
        # Add event to processing queue
        self._event_queue.put(event)
        
        return event
    
    def clear_listeners(self, event_class: Type[Event]) -> None:
        """Remove all listeners for a specific event."""
        if event_class in self._listeners:
            del self._listeners[event_class]
    
    def clear_all_listeners(self) -> None:
        """Remove all listeners for all events."""
        self._listeners.clear()
    
    def shutdown(self):
        """Shutdown the async backend and stop worker threads."""
        self._running = False
        
        # Send shutdown signals to workers
        for _ in self._workers:
            self._event_queue.put(None)
        
        # Wait for workers to finish
        for worker in self._workers:
            worker.join(timeout=5)
        
        print("AsyncBackend shutdown complete")


class LoggingBackend(BackendInterface):
    """
    Logging backend that logs all events and listener calls.
    
    This backend is useful for debugging and monitoring event flow.
    """
    
    def __init__(self):
        """Initialize the logging backend."""
        self._listeners: Dict[Type[Event], List[tuple[int, Callable[[Event], Any]]]] = {}
        self._event_log = []
    
    def add_listener(
        self, 
        event_class: Type[Event], 
        listener: Callable[[Event], Any], 
        priority: int = 0
    ) -> None:
        """Add a listener for a specific event."""
        if not callable(listener):
            raise ValueError("Listener must be callable")
        
        if event_class not in self._listeners:
            self._listeners[event_class] = []
        
        self._listeners[event_class].append((priority, listener))
        self._listeners[event_class].sort(key=lambda x: x[0], reverse=True)
        
        print(f"📝 [LoggingBackend] Added listener {listener.__name__} for {event_class.__name__} (priority: {priority})")
    
    def remove_listener(
        self, 
        event_class: Type[Event], 
        listener: Callable[[Event], Any]
    ) -> None:
        """Remove a listener for a specific event."""
        if event_class in self._listeners:
            self._listeners[event_class] = [
                (priority, lst) for priority, lst in self._listeners[event_class]
                if lst != listener
            ]
            print(f"📝 [LoggingBackend] Removed listener {listener.__name__} for {event_class.__name__}")
    
    def get_listeners(self, event_class: Type[Event]) -> List[Callable[[Event], Any]]:
        """Get all listeners for a specific event."""
        if event_class not in self._listeners:
            return []
        
        return [listener for _, listener in self._listeners[event_class]]
    
    def has_listeners(self, event_class: Type[Event]) -> bool:
        """Check if an event has any listeners."""
        return event_class in self._listeners and len(self._listeners[event_class]) > 0
    
    def dispatch(self, event: Event) -> Event:
        """Dispatch an event and log all activity."""
        if not isinstance(event, Event):
            raise ValueError("Event must be an instance of Event")
        
        event_class = type(event)
        timestamp = time.time()
        
        print(f"📝 [LoggingBackend] Dispatching {event_class.__name__} at {timestamp}")
        
        # Log the event
        self._event_log.append({
            'timestamp': timestamp,
            'event_class': event_class.__name__,
            'event': event
        })
        
        if not self.has_listeners(event_class):
            print(f"📝 [LoggingBackend] No listeners for {event_class.__name__}")
            return event
        
        # Get listeners for this event
        listeners = self.get_listeners(event_class)
        
        print(f"📝 [LoggingBackend] Found {len(listeners)} listeners for {event_class.__name__}")
        
        # Call each listener
        for i, listener in enumerate(listeners):
            try:
                print(f"📝 [LoggingBackend] Calling listener {i+1}: {listener.__name__}")
                listener(event)
                
                # Check if propagation was stopped
                if event.is_propagation_stopped():
                    print(f"📝 [LoggingBackend] Event propagation stopped by {listener.__name__}")
                    break
                    
            except Exception as e:
                print(f"📝 [LoggingBackend] Error in listener {listener.__name__}: {e}")
                continue
        
        print(f"📝 [LoggingBackend] Finished dispatching {event_class.__name__}")
        return event
    
    def clear_listeners(self, event_class: Type[Event]) -> None:
        """Remove all listeners for a specific event."""
        if event_class in self._listeners:
            del self._listeners[event_class]
            print(f"📝 [LoggingBackend] Cleared all listeners for {event_class.__name__}")
    
    def clear_all_listeners(self) -> None:
        """Remove all listeners for all events."""
        self._listeners.clear()
        print("📝 [LoggingBackend] Cleared all listeners")
    
    def get_event_log(self):
        """Get the event log for analysis."""
        return self._event_log.copy()


class EventProcessor:
    """Example event processor that demonstrates different backends."""
    
    def __init__(self):
        self.dispatcher = EventDispatcher()
    
    def switch_to_async_backend(self):
        """Switch to asynchronous event processing."""
        print("🔄 Switching to AsyncBackend...")
        async_backend = AsyncBackend(max_workers=3)
        self.dispatcher.set_backend(async_backend)
        return async_backend
    
    def switch_to_logging_backend(self):
        """Switch to logging event processing."""
        print("🔄 Switching to LoggingBackend...")
        logging_backend = LoggingBackend()
        self.dispatcher.set_backend(logging_backend)
        return logging_backend
    
    def add_event_handlers(self):
        """Add event handlers to the dispatcher."""
        
        def handle_async_event(event: AsyncEvent):
            print(f"🔄 Processing async event: {event.name}")
            time.sleep(0.1)  # Simulate some work
            event.processed_at = time.time()
            print(f"✅ Async event {event.name} processed at {event.processed_at}")
        
        def handle_async_event_high_priority(event: AsyncEvent):
            print(f"🚀 High priority processing: {event.name}")
        
        self.dispatcher.add_listener(AsyncEvent, handle_async_event)
        self.dispatcher.add_listener(AsyncEvent, handle_async_event_high_priority, priority=100)
    
    def process_events(self, backend_type: str):
        """Process events using the specified backend."""
        print(f"\n🎯 Processing events with {backend_type} backend")
        print("-" * 50)
        
        # Create and dispatch events
        events = [
            AsyncEvent("user_login", {"user_id": "123", "timestamp": time.time()}),
            AsyncEvent("data_export", {"export_id": "456", "format": "csv"}),
            AsyncEvent("notification_sent", {"notification_id": "789", "recipient": "user@example.com"})
        ]
        
        start_time = time.time()
        
        for event in events:
            print(f"📤 Dispatching event: {event.name}")
            self.dispatcher.dispatch(event)
        
        # Wait a bit for async processing to complete
        if backend_type == "AsyncBackend":
            time.sleep(1)
        
        end_time = time.time()
        print(f"⏱️  Total processing time: {end_time - start_time:.3f} seconds")


def main():
    """Main function demonstrating backend flexibility."""
    print("🚀 Rhapsody Signal - Backend Flexibility Example")
    print("=" * 60)
    
    processor = EventProcessor()
    processor.add_event_handlers()
    
    # Test with default backend (InProcessBackend)
    print("\n1️⃣  Testing with default InProcessBackend:")
    processor.process_events("InProcessBackend")
    
    # Test with logging backend
    logging_backend = processor.switch_to_logging_backend()
    processor.process_events("LoggingBackend")
    
    # Test with async backend
    async_backend = processor.switch_to_async_backend()
    processor.process_events("AsyncBackend")
    
    # Show event log from logging backend
    print(f"\n📊 Event log from LoggingBackend:")
    event_log = logging_backend.get_event_log()
    for entry in event_log:
        print(f"  - {entry['timestamp']:.3f}: {entry['event_class']}")
    
    # Cleanup
    if hasattr(async_backend, 'shutdown'):
        async_backend.shutdown()
    
    print("\n✅ Backend flexibility example completed!")


if __name__ == "__main__":
    main()
