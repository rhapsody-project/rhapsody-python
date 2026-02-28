# Creating Custom Backends

This guide covers how to create custom backend implementations for the Rhapsody Signal framework. You'll learn how to implement the `BackendInterface`, create specialized backends, and integrate them with your event dispatcher.

## Understanding the Backend Interface

All custom backends must implement the `BackendInterface` abstract base class:

```python
from abc import ABC, abstractmethod
from typing import Any, Callable, Dict, List, Type
from rhapsody_signal import Event

class BackendInterface(ABC):
    """Interface for event dispatching backends."""
    
    @abstractmethod
    def add_listener(
        self, 
        event_class: Type[Event], 
        listener: Callable[[Event], Any], 
        priority: int = 0
    ) -> None:
        """Add a listener for a specific event."""
        pass
    
    @abstractmethod
    def remove_listener(
        self, 
        event_class: Type[Event], 
        listener: Callable[[Event], Any]
    ) -> None:
        """Remove a listener for a specific event."""
        pass
    
    @abstractmethod
    def get_listeners(self, event_class: Type[Event]) -> List[Callable[[Event], Any]]:
        """Get all listeners for a specific event."""
        pass
    
    @abstractmethod
    def has_listeners(self, event_class: Type[Event]) -> bool:
        """Check if an event has any listeners."""
        pass
    
    @abstractmethod
    def dispatch(self, event: Event) -> Event:
        """Dispatch an event to all registered listeners."""
        pass
    
    @abstractmethod
    def clear_listeners(self, event_class: Type[Event]) -> None:
        """Remove all listeners for a specific event."""
        pass
    
    @abstractmethod
    def clear_all_listeners(self) -> None:
        """Remove all listeners for all events."""
        pass
```

## Basic Custom Backend Implementation

Here's a simple example of a custom backend that logs all events:

```python
from rhapsody_signal import BackendInterface, Event
from typing import Any, Callable, Dict, List, Type
import logging

class LoggingBackend(BackendInterface):
    """Backend that logs all events and their listeners."""
    
    def __init__(self, logger_name: str = "event_backend"):
        self.logger = logging.getLogger(logger_name)
        self._listeners: Dict[Type[Event], List[Callable[[Event], Any]]] = {}
    
    def add_listener(
        self, 
        event_class: Type[Event], 
        listener: Callable[[Event], Any], 
        priority: int = 0
    ) -> None:
        """Add a listener with priority support."""
        if event_class not in self._listeners:
            self._listeners[event_class] = []
        
        # Add listener with priority (higher numbers = higher priority)
        self._listeners[event_class].append((priority, listener))
        # Sort by priority (highest first)
        self._listeners[event_class].sort(key=lambda x: x[0], reverse=True)
        
        self.logger.info(f"Added listener {listener.__name__} for {event_class.__name__} with priority {priority}")
    
    def remove_listener(
        self, 
        event_class: Type[Event], 
        listener: Callable[[Event], Any]
    ) -> None:
        """Remove a specific listener."""
        if event_class in self._listeners:
            # Remove listener (keeping priority structure)
            self._listeners[event_class] = [
                (priority, l) for priority, l in self._listeners[event_class] 
                if l != listener
            ]
            
            if not self._listeners[event_class]:
                del self._listeners[event_class]
            
            self.logger.info(f"Removed listener {listener.__name__} for {event_class.__name__}")
    
    def get_listeners(self, event_class: Type[Event]) -> List[Callable[[Event], Any]]:
        """Get all listeners for an event, ordered by priority."""
        if event_class not in self._listeners:
            return []
        
        # Return only the listener functions (without priorities)
        return [listener for priority, listener in self._listeners[event_class]]
    
    def has_listeners(self, event_class: Type[Event]) -> bool:
        """Check if an event has any listeners."""
        return event_class in self._listeners and bool(self._listeners[event_class])
    
    def dispatch(self, event: Event) -> Event:
        """Dispatch event to all registered listeners with logging."""
        event_class = event.__class__
        
        if not self.has_listeners(event_class):
            self.logger.debug(f"No listeners for {event_class.__name__}")
            return event
        
        self.logger.info(f"Dispatching {event_class.__name__} to {len(self.get_listeners(event_class))} listeners")
        
        for priority, listener in self._listeners[event_class]:
            try:
                self.logger.debug(f"Executing listener {listener.__name__} with priority {priority}")
                listener(event)
                
                # Check if propagation was stopped
                if event.is_propagation_stopped():
                    self.logger.debug(f"Event propagation stopped by {listener.__name__}")
                    break
                    
            except Exception as e:
                self.logger.error(f"Error in listener {listener.__name__}: {e}")
        
        return event
    
    def clear_listeners(self, event_class: Type[Event]) -> None:
        """Remove all listeners for a specific event."""
        if event_class in self._listeners:
            count = len(self._listeners[event_class])
            del self._listeners[event_class]
            self.logger.info(f"Cleared {count} listeners for {event_class.__name__}")
    
    def clear_all_listeners(self) -> None:
        """Remove all listeners for all events."""
        total_count = sum(len(listeners) for listeners in self._listeners.values())
        self._listeners.clear()
        self.logger.info(f"Cleared all {total_count} listeners")
```

## Asynchronous Backend Implementation

Create a backend that processes events asynchronously:

```python
import asyncio
import threading
from concurrent.futures import ThreadPoolExecutor
from rhapsody_signal import BackendInterface, Event
from typing import Any, Callable, Dict, List, Type
import logging

class AsyncBackend(BackendInterface):
    """Backend that processes events asynchronously."""
    
    def __init__(self, max_workers: int = 4, queue_size: int = 1000):
        self.logger = logging.getLogger("async_backend")
        self.max_workers = max_workers
        self.queue_size = queue_size
        
        # Thread pool for executing listeners
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        
        # Event queue and processing thread
        self.event_queue = asyncio.Queue(maxsize=queue_size)
        self.processing_thread = None
        self.running = False
        
        # Listener storage
        self._listeners: Dict[Type[Event], List[Callable[[Event], Any]]] = {}
        
        # Start processing thread
        self.start_processing()
    
    def start_processing(self):
        """Start the event processing thread."""
        if not self.running:
            self.running = True
            self.processing_thread = threading.Thread(target=self._process_events, daemon=True)
            self.processing_thread.start()
            self.logger.info("Async backend processing started")
    
    def stop_processing(self):
        """Stop the event processing thread."""
        self.running = False
        if self.processing_thread:
            self.processing_thread.join()
            self.executor.shutdown(wait=True)
            self.logger.info("Async backend processing stopped")
    
    def _process_events(self):
        """Main event processing loop."""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            loop.run_until_complete(self._event_processor())
        finally:
            loop.close()
    
    async def _event_processor(self):
        """Process events from the queue."""
        while self.running:
            try:
                # Get event from queue with timeout
                event = await asyncio.wait_for(self.event_queue.get(), timeout=1.0)
                await self._process_single_event(event)
                self.event_queue.task_done()
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                self.logger.error(f"Error in event processor: {e}")
    
    async def _process_single_event(self, event: Event):
        """Process a single event."""
        event_class = event.__class__
        
        if not self.has_listeners(event_class):
            return
        
        self.logger.debug(f"Processing {event_class.__name__} asynchronously")
        
        # Execute listeners in thread pool
        for listener in self.get_listeners(event_class):
            try:
                # Submit listener to thread pool
                future = self.executor.submit(listener, event)
                
                # Wait for completion (with timeout)
                await asyncio.get_event_loop().run_in_executor(
                    None, future.result, 30  # 30 second timeout
                )
                
                if event.is_propagation_stopped():
                    break
                    
            except Exception as e:
                self.logger.error(f"Error in async listener {listener.__name__}: {e}")
    
    def add_listener(
        self, 
        event_class: Type[Event], 
        listener: Callable[[Event], Any], 
        priority: int = 0
    ) -> None:
        """Add a listener with priority support."""
        if event_class not in self._listeners:
            self._listeners[event_class] = []
        
        self._listeners[event_class].append((priority, listener))
        self._listeners[event_class].sort(key=lambda x: x[0], reverse=True)
        
        self.logger.info(f"Added async listener {listener.__name__} for {event_class.__name__}")
    
    def remove_listener(
        self, 
        event_class: Type[Event], 
        listener: Callable[[Event], Any]
    ) -> None:
        """Remove a specific listener."""
        if event_class in self._listeners:
            self._listeners[event_class] = [
                (priority, l) for priority, l in self._listeners[event_class] 
                if l != listener
            ]
            
            if not self._listeners[event_class]:
                del self._listeners[event_class]
    
    def get_listeners(self, event_class: Type[Event]) -> List[Callable[[Event], Any]]:
        """Get all listeners for an event."""
        if event_class not in self._listeners:
            return []
        return [listener for priority, listener in self._listeners[event_class]]
    
    def has_listeners(self, event_class: Type[Event]) -> bool:
        """Check if an event has any listeners."""
        return event_class in self._listeners and bool(self._listeners[event_class])
    
    def dispatch(self, event: Event) -> Event:
        """Queue event for asynchronous processing."""
        try:
            # Add event to queue (non-blocking)
            asyncio.run_coroutine_threadsafe(
                self.event_queue.put(event), 
                asyncio.get_event_loop()
            )
            self.logger.debug(f"Queued {event.__class__.__name__} for async processing")
        except Exception as e:
            self.logger.error(f"Failed to queue event: {e}")
        
        return event
    
    def clear_listeners(self, event_class: Type[Event]) -> None:
        """Remove all listeners for a specific event."""
        if event_class in self._listeners:
            del self._listeners[event_class]
    
    def clear_all_listeners(self) -> None:
        """Remove all listeners for all events."""
        self._listeners.clear()
    
    def __del__(self):
        """Cleanup when backend is destroyed."""
        self.stop_processing()
```

## Database-Backed Backend

Create a backend that stores events in a database:

```python
import sqlite3
import json
from datetime import datetime
from rhapsody_signal import BackendInterface, Event
from typing import Any, Callable, Dict, List, Type
import logging

class DatabaseBackend(BackendInterface):
    """Backend that stores events in a database and processes them."""
    
    def __init__(self, db_path: str = "events.db"):
        self.logger = logging.getLogger("database_backend")
        self.db_path = db_path
        self._listeners: Dict[Type[Event], List[Callable[[Event], Any]]] = {}
        
        # Initialize database
        self._init_database()
    
    def _init_database(self):
        """Initialize the database schema."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,
                    event_data TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    processed INTEGER DEFAULT 0
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS listeners (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,
                    listener_name TEXT NOT NULL,
                    priority INTEGER DEFAULT 0
                )
            """)
            
            conn.commit()
            self.logger.info("Database backend initialized")
    
    def add_listener(
        self, 
        event_class: Type[Event], 
        listener: Callable[[Event], Any], 
        priority: int = 0
    ) -> None:
        """Add a listener and store it in the database."""
        if event_class not in self._listeners:
            self._listeners[event_class] = []
        
        self._listeners[event_class].append((priority, listener))
        self._listeners[event_class].sort(key=lambda x: x[0], reverse=True)
        
        # Store listener in database
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO listeners (event_type, listener_name, priority)
                VALUES (?, ?, ?)
            """, (event_class.__name__, listener.__name__, priority))
            conn.commit()
        
        self.logger.info(f"Added database listener {listener.__name__} for {event_class.__name__}")
    
    def remove_listener(
        self, 
        event_class: Type[Event], 
        listener: Callable[[Event], Any]
    ) -> None:
        """Remove a listener from memory and database."""
        if event_class in self._listeners:
            self._listeners[event_class] = [
                (priority, l) for priority, l in self._listeners[event_class] 
                if l != listener
            ]
            
            if not self._listeners[event_class]:
                del self._listeners[event_class]
        
        # Remove from database
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                DELETE FROM listeners 
                WHERE event_type = ? AND listener_name = ?
            """, (event_class.__name__, listener.__name__))
            conn.commit()
    
    def get_listeners(self, event_class: Type[Event]) -> List[Callable[[Event], Any]]:
        """Get all listeners for an event."""
        if event_class not in self._listeners:
            return []
        return [listener for priority, listener in self._listeners[event_class]]
    
    def has_listeners(self, event_class: Type[Event]) -> bool:
        """Check if an event has any listeners."""
        return event_class in self._listeners and bool(self._listeners[event_class])
    
    def dispatch(self, event: Event) -> Event:
        """Store event in database and process it."""
        event_class = event.__class__
        
        # Store event in database
        event_data = {
            'event_type': event_class.__name__,
            'data': event.data,
            'attributes': {k: v for k, v in event.__dict__.items() 
                          if not k.startswith('_')}
        }
        
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO events (event_type, event_data, timestamp)
                VALUES (?, ?, ?)
            """, (
                event_class.__name__,
                json.dumps(event_data),
                datetime.now().isoformat()
            ))
            conn.commit()
        
        self.logger.info(f"Stored {event_class.__name__} in database")
        
        # Process event if there are listeners
        if self.has_listeners(event_class):
            self._process_event(event)
        
        return event
    
    def _process_event(self, event: Event):
        """Process a stored event."""
        event_class = event.__class__
        
        for priority, listener in self._listeners[event_class]:
            try:
                self.logger.debug(f"Executing listener {listener.__name__} with priority {priority}")
                listener(event)
                
                if event.is_propagation_stopped():
                    break
                    
            except Exception as e:
                self.logger.error(f"Error in listener {listener.__name__}: {e}")
    
    def clear_listeners(self, event_class: Type[Event]) -> None:
        """Remove all listeners for a specific event."""
        if event_class in self._listeners:
            del self._listeners[event_class]
        
        # Clear from database
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM listeners WHERE event_type = ?", (event_class.__name__,))
            conn.commit()
    
    def clear_all_listeners(self) -> None:
        """Remove all listeners for all events."""
        self._listeners.clear()
        
        # Clear all from database
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM listeners")
            conn.commit()
    
    def get_stored_events(self, event_type: str = None, limit: int = 100) -> List[Dict]:
        """Retrieve stored events from database."""
        with sqlite3.connect(self.db_path) as conn:
            if event_type:
                cursor = conn.execute("""
                    SELECT * FROM events 
                    WHERE event_type = ? 
                    ORDER BY timestamp DESC 
                    LIMIT ?
                """, (event_type, limit))
            else:
                cursor = conn.execute("""
                    SELECT * FROM events 
                    ORDER BY timestamp DESC 
                    LIMIT ?
                """, (limit,))
            
            columns = [description[0] for description in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    def mark_event_processed(self, event_id: int):
        """Mark an event as processed."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("UPDATE events SET processed = 1 WHERE id = ?", (event_id,))
            conn.commit()
```

## Redis Backend for Distributed Systems

Create a backend that uses Redis for distributed event processing:

```python
import redis
import json
import pickle
from datetime import datetime
from rhapsody_signal import BackendInterface, Event
from typing import Any, Callable, Dict, List, Type
import logging

class RedisBackend(BackendInterface):
    """Backend that uses Redis for distributed event processing."""
    
    def __init__(self, host: str = 'localhost', port: int = 6379, db: int = 0):
        self.logger = logging.getLogger("redis_backend")
        self.redis_client = redis.Redis(host=host, port=port, db=db, decode_responses=False)
        self._listeners: Dict[Type[Event], List[Callable[[Event], Any]]] = {}
        
        # Test connection
        try:
            self.redis_client.ping()
            self.logger.info(f"Connected to Redis at {host}:{port}")
        except redis.ConnectionError as e:
            self.logger.error(f"Failed to connect to Redis: {e}")
            raise
    
    def add_listener(
        self, 
        event_class: Type[Event], 
        listener: Callable[[Event], Any], 
        priority: int = 0
    ) -> None:
        """Add a listener and store it in Redis."""
        if event_class not in self._listeners:
            self._listeners[event_class] = []
        
        self._listeners[event_class].append((priority, listener))
        self._listeners[event_class].sort(key=lambda x: x[0], reverse=True)
        
        # Store listener info in Redis
        listener_key = f"listeners:{event_class.__name__}"
        listener_data = {
            'name': listener.__name__,
            'priority': priority,
            'module': listener.__module__
        }
        
        self.redis_client.hset(listener_key, listener.__name__, json.dumps(listener_data))
        self.redis_client.expire(listener_key, 3600)  # Expire after 1 hour
        
        self.logger.info(f"Added Redis listener {listener.__name__} for {event_class.__name__}")
    
    def remove_listener(
        self, 
        event_class: Type[Event], 
        listener: Callable[[Event], Any]
    ) -> None:
        """Remove a listener from memory and Redis."""
        if event_class in self._listeners:
            self._listeners[event_class] = [
                (priority, l) for priority, l in self._listeners[event_class] 
                if l != listener
            ]
            
            if not self._listeners[event_class]:
                del self._listeners[event_class]
        
        # Remove from Redis
        listener_key = f"listeners:{event_class.__name__}"
        self.redis_client.hdel(listener_key, listener.__name__)
    
    def get_listeners(self, event_class: Type[Event]) -> List[Callable[[Event], Any]]:
        """Get all listeners for an event."""
        if event_class not in self._listeners:
            return []
        return [listener for priority, listener in self._listeners[event_class]]
    
    def has_listeners(self, event_class: Type[Event]) -> bool:
        """Check if an event has any listeners."""
        return event_class in self._listeners and bool(self._listeners[event_class])
    
    def dispatch(self, event: Event) -> Event:
        """Store event in Redis and process it."""
        event_class = event.__class__
        
        # Create event data for Redis
        event_data = {
            'event_type': event_class.__name__,
            'data': event.data,
            'attributes': {k: v for k, v in event.__dict__.items() 
                          if not k.startswith('_')},
            'timestamp': datetime.now().isoformat()
        }
        
        # Store event in Redis
        event_key = f"event:{event_class.__name__}:{datetime.now().timestamp()}"
        self.redis_client.setex(
            event_key, 
            3600,  # Expire after 1 hour
            pickle.dumps(event_data)
        )
        
        # Add to event queue
        queue_key = f"queue:{event_class.__name__}"
        self.redis_client.lpush(queue_key, event_key)
        self.redis_client.expire(queue_key, 3600)
        
        self.logger.info(f"Stored {event_class.__name__} in Redis")
        
        # Process event if there are local listeners
        if self.has_listeners(event_class):
            self._process_event(event)
        
        return event
    
    def _process_event(self, event: Event):
        """Process a Redis event."""
        event_class = event.__class__
        
        for priority, listener in self._listeners[event_class]:
            try:
                self.logger.debug(f"Executing listener {listener.__name__} with priority {priority}")
                listener(event)
                
                if event.is_propagation_stopped():
                    break
                    
            except Exception as e:
                self.logger.error(f"Error in listener {listener.__name__}: {e}")
    
    def clear_listeners(self, event_class: Type[Event]) -> None:
        """Remove all listeners for a specific event."""
        if event_class in self._listeners:
            del self._listeners[event_class]
        
        # Clear from Redis
        listener_key = f"listeners:{event_class.__name__}"
        self.redis_client.delete(listener_key)
    
    def clear_all_listeners(self) -> None:
        """Remove all listeners for all events."""
        self._listeners.clear()
        
        # Clear all listener keys from Redis
        pattern = "listeners:*"
        for key in self.redis_client.scan_iter(match=pattern):
            self.redis_client.delete(key)
    
    def get_queued_events(self, event_type: str, limit: int = 100) -> List[Dict]:
        """Get events queued for processing."""
        queue_key = f"queue:{event_type}"
        event_keys = self.redis_client.lrange(queue_key, 0, limit - 1)
        
        events = []
        for event_key in event_keys:
            try:
                event_data = self.redis_client.get(event_key)
                if event_data:
                    events.append(pickle.loads(event_data))
            except Exception as e:
                self.logger.error(f"Error loading event {event_key}: {e}")
        
        return events
    
    def process_queued_events(self, event_type: str, batch_size: int = 10):
        """Process queued events in batches."""
        queue_key = f"queue:{event_type}"
        
        for _ in range(batch_size):
            # Get event from queue
            event_key = self.redis_client.rpop(queue_key)
            if not event_key:
                break
            
            try:
                # Load event data
                event_data = self.redis_client.get(event_key)
                if event_data:
                    event_info = pickle.loads(event_data)
                    self.logger.info(f"Processing queued event: {event_info['event_type']}")
                    
                    # Process with local listeners if available
                    if self.has_listeners(event_type):
                        # Create event instance (simplified)
                        event = Event()
                        event._data = event_info.get('data', {})
                        self._process_event(event)
                
                # Remove processed event
                self.redis_client.delete(event_key)
                
            except Exception as e:
                self.logger.error(f"Error processing queued event: {e}")
```

## Backend Factory Pattern

Create a factory for managing different backend types:

```python
from rhapsody_signal import BackendInterface, InProcessBackend
from typing import Dict, Type, Any
import logging

class BackendFactory:
    """Factory for creating and managing different backend types."""
    
    def __init__(self):
        self.logger = logging.getLogger("backend_factory")
        self._backend_classes: Dict[str, Type[BackendInterface]] = {}
        self._backend_instances: Dict[str, BackendInterface] = {}
        
        # Register built-in backends
        self.register_backend('in_process', InProcessBackend)
    
    def register_backend(self, name: str, backend_class: Type[BackendInterface]):
        """Register a new backend class."""
        if not issubclass(backend_class, BackendInterface):
            raise ValueError(f"Backend class must implement BackendInterface")
        
        self._backend_classes[name] = backend_class
        self.logger.info(f"Registered backend: {name}")
    
    def create_backend(self, name: str, **kwargs) -> BackendInterface:
        """Create a new backend instance."""
        if name not in self._backend_classes:
            raise ValueError(f"Unknown backend type: {name}")
        
        backend_class = self._backend_classes[name]
        backend = backend_class(**kwargs)
        
        self.logger.info(f"Created {name} backend instance")
        return backend
    
    def get_or_create_backend(self, name: str, **kwargs) -> BackendInterface:
        """Get existing backend instance or create a new one."""
        if name not in self._backend_instances:
            self._backend_instances[name] = self.create_backend(name, **kwargs)
        
        return self._backend_instances[name]
    
    def get_backend(self, name: str) -> BackendInterface:
        """Get an existing backend instance."""
        if name not in self._backend_instances:
            raise KeyError(f"Backend '{name}' not found. Create it first.")
        
        return self._backend_instances[name]
    
    def list_backends(self) -> List[str]:
        """List all registered backend types."""
        return list(self._backend_classes.keys())
    
    def list_instances(self) -> List[str]:
        """List all created backend instances."""
        return list(self._backend_instances.keys())

# Usage
factory = BackendFactory()

# Register custom backends
factory.register_backend('logging', LoggingBackend)
factory.register_backend('async', AsyncBackend)
factory.register_backend('database', DatabaseBackend)
factory.register_backend('redis', RedisBackend)

# Create backends
logging_backend = factory.create_backend('logging', logger_name="custom_logger")
async_backend = factory.create_backend('async', max_workers=8, queue_size=2000)
database_backend = factory.create_backend('database', db_path="events.db")
redis_backend = factory.create_backend('redis', host="localhost", port=6379)

# Use in dispatcher
dispatcher = EventDispatcher()
dispatcher.add_backend('logging', logging_backend)
dispatcher.add_backend('async', async_backend)
dispatcher.add_backend('database', database_backend)
dispatcher.add_backend('redis', redis_backend)
```

## Testing Custom Backends

Create test utilities for your custom backends:

```python
import unittest
from unittest.mock import Mock, patch
from rhapsody_signal import Event, EventDispatcher
from your_backends import LoggingBackend, AsyncBackend

class TestLoggingBackend(unittest.TestCase):
    def setUp(self):
        self.backend = LoggingBackend()
        self.event = Event()
    
    def test_add_listener(self):
        """Test adding a listener."""
        listener = Mock()
        self.backend.add_listener(Event, listener)
        
        self.assertTrue(self.backend.has_listeners(Event))
        self.assertIn(listener, self.backend.get_listeners(Event))
    
    def test_remove_listener(self):
        """Test removing a listener."""
        listener = Mock()
        self.backend.add_listener(Event, listener)
        self.backend.remove_listener(Event, listener)
        
        self.assertFalse(self.backend.has_listeners(Event))
        self.assertNotIn(listener, self.backend.get_listeners(Event))
    
    def test_dispatch(self):
        """Test event dispatching."""
        listener = Mock()
        self.backend.add_listener(Event, listener)
        
        result = self.backend.dispatch(self.event)
        
        listener.assert_called_once_with(self.event)
        self.assertEqual(result, self.event)
    
    def test_priority_ordering(self):
        """Test listener priority ordering."""
        low_priority = Mock()
        high_priority = Mock()
        
        self.backend.add_listener(Event, low_priority, priority=10)
        self.backend.add_listener(Event, high_priority, priority=100)
        
        listeners = self.backend.get_listeners(Event)
        self.assertEqual(listeners[0], high_priority)
        self.assertEqual(listeners[1], low_priority)

class TestAsyncBackend(unittest.TestCase):
    def setUp(self):
        self.backend = AsyncBackend(max_workers=2)
    
    def tearDown(self):
        self.backend.stop_processing()
    
    def test_async_dispatch(self):
        """Test asynchronous event dispatching."""
        listener = Mock()
        self.backend.add_listener(Event, listener)
        
        # Dispatch event
        event = Event()
        result = self.backend.dispatch(event)
        
        # Event should be queued but not processed immediately
        self.assertEqual(result, event)
        
        # Wait for processing
        import time
        time.sleep(0.1)
        
        # Listener should have been called
        listener.assert_called_once_with(event)

if __name__ == '__main__':
    unittest.main()
```

## Best Practices for Custom Backends

### Design Principles
- **Single Responsibility**: Each backend should have one clear purpose
- **Interface Compliance**: Always implement the complete `BackendInterface`
- **Error Handling**: Handle errors gracefully and log them appropriately
- **Resource Management**: Properly manage resources (connections, threads, etc.)

### Performance Considerations
- **Async Processing**: Use async backends for I/O-bound operations
- **Batching**: Implement batching for high-volume event processing
- **Connection Pooling**: Reuse connections for database/Redis backends
- **Memory Management**: Avoid memory leaks in long-running backends

### Monitoring and Debugging
- **Comprehensive Logging**: Log all important operations and errors
- **Metrics Collection**: Track performance metrics (processing time, queue size, etc.)
- **Health Checks**: Implement health check methods for production use
- **Error Reporting**: Provide detailed error information for debugging

### Testing Strategies
- **Unit Tests**: Test each backend method independently
- **Integration Tests**: Test backend integration with the dispatcher
- **Performance Tests**: Test backend performance under load
- **Mock Dependencies**: Use mocks for external dependencies

## Next Steps

Now that you know how to create custom backends, learn about:

- [Framework Integration](./07-framework-integration.md) - How to integrate with Flask, FastAPI, and other frameworks
- [Best Practices](./08-best-practices.md) - Advanced patterns and recommendations
- [Examples](./examples/) - Working examples for different use cases

