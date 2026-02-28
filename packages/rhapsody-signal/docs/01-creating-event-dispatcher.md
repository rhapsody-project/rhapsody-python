# Creating an Event Dispatcher

The EventDispatcher is the central component of Rhapsody Signal that manages event dispatching and listener registration. This guide covers how to create and configure event dispatchers for different use cases.

## Basic Event Dispatcher Creation

The simplest way to create an event dispatcher is with the default configuration:

```python
from rhapsody_signal import EventDispatcher

# Create a dispatcher with default in-process backend
dispatcher = EventDispatcher()
```

## Custom Backend Configuration

You can specify a custom backend when creating the dispatcher:

```python
from rhapsody_signal import EventDispatcher, InProcessBackend

# Create a custom backend instance
custom_backend = InProcessBackend()

# Create dispatcher with custom backend
dispatcher = EventDispatcher(default_backend=custom_backend)
```

## Multiple Backend Configuration

For more complex scenarios, you can add multiple backends to a single dispatcher:

```python
from rhapsody_signal import EventDispatcher, InProcessBackend

# Create dispatcher
dispatcher = EventDispatcher()

# Add multiple backends
dispatcher.add_backend('default', InProcessBackend())
dispatcher.add_backend('async', AsyncBackend())  # Custom async backend
dispatcher.add_backend('queue', QueueBackend())  # Custom queue backend
```

## Backend Management

### Adding Backends

```python
# Add a new backend with a specific name
dispatcher.add_backend('redis', RedisBackend())

# Add a backend with configuration
redis_backend = RedisBackend(
    host='localhost',
    port=6379,
    db=0
)
dispatcher.add_backend('redis', redis_backend)
```

### Accessing Backends

```python
# Get the default backend
default_backend = dispatcher.backend

# Get all backends
all_backends = dispatcher.backends

# Get a specific backend by name
redis_backend = dispatcher.backends['redis']
```

### Backend Validation

The dispatcher automatically validates that backends implement the required interface:

```python
from rhapsody_signal import BackendInterface

class InvalidBackend:
    """This class doesn't implement BackendInterface"""
    pass

try:
    dispatcher.add_backend('invalid', InvalidBackend())
except ValueError as e:
    print(f"Error: {e}")  # Will raise an error
```

## Configuration Examples

### Development Environment

```python
from rhapsody_signal import EventDispatcher, InProcessBackend

# Simple dispatcher for development
dispatcher = EventDispatcher()

# Add logging backend for debugging
dispatcher.add_backend('logging', LoggingBackend(level='DEBUG'))
```

### Production Environment

```python
from rhapsody_signal import EventDispatcher, InProcessBackend

# Production dispatcher with multiple backends
dispatcher = EventDispatcher()

# Primary backend for immediate processing
dispatcher.add_backend('primary', InProcessBackend())

# Async backend for non-critical events
dispatcher.add_backend('async', AsyncBackend(
    worker_count=4,
    queue_size=1000
))

# Persistence backend for audit trails
dispatcher.add_backend('audit', DatabaseBackend(
    connection_string="postgresql://user:pass@localhost/events"
))
```

### Testing Environment

```python
from rhapsody_signal import EventDispatcher, InProcessBackend

# Test dispatcher with mock backend
dispatcher = EventDispatcher()

# Mock backend for testing
dispatcher.add_backend('test', MockBackend())

# Test backend for assertions
dispatcher.add_backend('assertions', TestAssertionBackend())
```

## Backend Naming Conventions

Use descriptive names for your backends:

```python
# Good naming
dispatcher.add_backend('user_events', InProcessBackend())
dispatcher.add_backend('order_events', InProcessBackend())
dispatcher.add_backend('notification_queue', QueueBackend())

# Avoid generic names
dispatcher.add_backend('backend1', InProcessBackend())  # Not descriptive
dispatcher.add_backend('b', InProcessBackend())         # Too short
```

## Error Handling

The dispatcher provides robust error handling:

```python
try:
    # Add a backend
    dispatcher.add_backend('new_backend', custom_backend)
except ValueError as e:
    print(f"Backend validation failed: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

## Complete Example

Here's a complete example showing different dispatcher configurations:

```python
from rhapsody_signal import EventDispatcher, InProcessBackend
from typing import Dict

class ApplicationEventDispatcher:
    """Application-level event dispatcher with multiple backends"""
    
    def __init__(self, config: Dict):
        self.dispatcher = EventDispatcher()
        self._setup_backends(config)
    
    def _setup_backends(self, config: Dict):
        """Setup backends based on configuration"""
        
        # Always add default backend
        self.dispatcher.add_backend('default', InProcessBackend())
        
        # Add async backend if configured
        if config.get('async_events', False):
            async_backend = AsyncBackend(
                worker_count=config.get('async_workers', 2)
            )
            self.dispatcher.add_backend('async', async_backend)
        
        # Add queue backend if configured
        if config.get('queue_events', False):
            queue_backend = QueueBackend(
                host=config.get('redis_host', 'localhost'),
                port=config.get('redis_port', 6379)
            )
            self.dispatcher.add_backend('queue', queue_backend)
    
    def get_dispatcher(self):
        """Get the configured event dispatcher"""
        return self.dispatcher

# Usage
config = {
    'async_events': True,
    'async_workers': 4,
    'queue_events': True,
    'redis_host': 'localhost',
    'redis_port': 6379
}

app_dispatcher = ApplicationEventDispatcher(config)
dispatcher = app_dispatcher.get_dispatcher()
```

## Next Steps

Now that you know how to create event dispatchers, learn about:

- [Creating Events](./02-creating-events.md) - How to define custom events
- [Using Event Dispatchers](./03-using-event-dispatchers.md) - How to integrate dispatchers into your code
- [Creating Custom Backends](./06-creating-custom-backends.md) - How to implement custom backend implementations

