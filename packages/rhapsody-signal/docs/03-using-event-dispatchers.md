# Using Event Dispatchers

This guide covers how to integrate event dispatchers into your Python code, including functions, classes, and different application architectures. You'll learn practical patterns for using event dispatchers effectively.

## Basic Integration Patterns

### Function-Level Integration

The simplest way to use an event dispatcher is to pass it to functions that need to dispatch events:

```python
from rhapsody_signal import EventDispatcher, Event

class UserCreatedEvent(Event):
    def __init__(self, user_id: str, username: str):
        super().__init__()
        self.user_id = user_id
        self.username = username

def create_user(user_data: dict, dispatcher: EventDispatcher) -> str:
    """Create a user and dispatch an event"""
    # Create user logic here
    user_id = "user_123"
    
    # Dispatch event
    event = UserCreatedEvent(user_id, user_data['username'])
    dispatcher.dispatch(event)
    
    return user_id

# Usage
dispatcher = EventDispatcher()
user_id = create_user({"username": "john_doe"}, dispatcher)
```

### Class-Level Integration

Classes can hold a reference to an event dispatcher:

```python
from rhapsody_signal import EventDispatcher, Event

class UserService:
    def __init__(self, dispatcher: EventDispatcher):
        self.dispatcher = dispatcher
    
    def create_user(self, username: str, email: str) -> str:
        """Create a user and dispatch events"""
        # Create user logic
        user_id = self._generate_user_id()
        
        # Dispatch user created event
        event = UserCreatedEvent(user_id, username)
        self.dispatcher.dispatch(event)
        
        return user_id
    
    def update_user(self, user_id: str, **updates) -> bool:
        """Update user and dispatch event"""
        # Update logic
        success = self._perform_update(user_id, updates)
        
        if success:
            event = UserUpdatedEvent(user_id, updates)
            self.dispatcher.dispatch(event)
        
        return success
    
    def _generate_user_id(self) -> str:
        """Generate a unique user ID"""
        return f"user_{int(time.time())}"

# Usage
dispatcher = EventDispatcher()
user_service = UserService(dispatcher)
user_id = user_service.create_user("john_doe", "john@example.com")
```

## Dependency Injection Patterns

### Constructor Injection

Pass the dispatcher through the constructor:

```python
from rhapsody_signal import EventDispatcher

class OrderService:
    def __init__(self, dispatcher: EventDispatcher):
        self.dispatcher = dispatcher
    
    def place_order(self, order_data: dict) -> str:
        # Order placement logic
        order_id = self._create_order(order_data)
        
        # Dispatch order placed event
        event = OrderPlacedEvent(order_id, order_data)
        self.dispatcher.dispatch(event)
        
        return order_id

class PaymentService:
    def __init__(self, dispatcher: EventDispatcher):
        self.dispatcher = dispatcher
    
    def process_payment(self, payment_data: dict) -> bool:
        # Payment processing logic
        success = self._process_payment(payment_data)
        
        if success:
            event = PaymentProcessedEvent(payment_data)
            self.dispatcher.dispatch(event)
        
        return success

# Usage
dispatcher = EventDispatcher()
order_service = OrderService(dispatcher)
payment_service = PaymentService(dispatcher)
```

### Factory Pattern

Create services using a factory that provides the dispatcher:

```python
from rhapsody_signal import EventDispatcher
from typing import Dict, Type

class ServiceFactory:
    def __init__(self, dispatcher: EventDispatcher):
        self.dispatcher = dispatcher
        self._services: Dict[Type, object] = {}
    
    def get_service(self, service_class: Type) -> object:
        """Get or create a service instance"""
        if service_class not in self._services:
            self._services[service_class] = service_class(self.dispatcher)
        return self._services[service_class]

# Usage
dispatcher = EventDispatcher()
factory = ServiceFactory(dispatcher)

order_service = factory.get_service(OrderService)
payment_service = factory.get_service(PaymentService)
```

## Module-Level Integration

### Centralized Dispatcher

Create a central dispatcher that can be imported throughout your application:

```python
# events.py
from rhapsody_signal import EventDispatcher

# Global event dispatcher instance
dispatcher = EventDispatcher()

# Export for use in other modules
__all__ = ['dispatcher']
```

```python
# user_service.py
from .events import dispatcher
from rhapsody_signal import Event

class UserCreatedEvent(Event):
    def __init__(self, user_id: str, username: str):
        super().__init__()
        self.user_id = user_id
        self.username = username

def create_user(username: str) -> str:
    user_id = "user_123"
    
    # Dispatch event using global dispatcher
    event = UserCreatedEvent(user_id, username)
    dispatcher.dispatch(event)
    
    return user_id
```

### Dispatcher Registry

Create a registry for managing multiple dispatchers:

```python
# dispatcher_registry.py
from rhapsody_signal import EventDispatcher
from typing import Dict

class DispatcherRegistry:
    def __init__(self):
        self._dispatchers: Dict[str, EventDispatcher] = {}
    
    def register(self, name: str, dispatcher: EventDispatcher) -> None:
        """Register a named dispatcher"""
        self._dispatchers[name] = dispatcher
    
    def get(self, name: str) -> EventDispatcher:
        """Get a dispatcher by name"""
        if name not in self._dispatchers:
            raise KeyError(f"Dispatcher '{name}' not found")
        return self._dispatchers[name]
    
    def get_default(self) -> EventDispatcher:
        """Get the default dispatcher"""
        return self.get('default')

# Global registry instance
registry = DispatcherRegistry()

# Initialize with default dispatcher
registry.register('default', EventDispatcher())
```

## Context Manager Pattern

Use context managers for temporary event dispatching:

```python
from contextlib import contextmanager
from rhapsody_signal import EventDispatcher, Event

@contextmanager
def event_context(dispatcher: EventDispatcher, event: Event):
    """Context manager for event dispatching"""
    try:
        # Pre-event logic
        yield dispatcher
        # Post-event logic
        dispatcher.dispatch(event)
    except Exception as e:
        # Dispatch error event
        error_event = EventErrorEvent(str(e), event)
        dispatcher.dispatch(error_event)
        raise

# Usage
with event_context(dispatcher, UserCreatedEvent("123", "john")):
    # Perform user creation logic
    create_user_in_database("john")
```

## Decorator Pattern

Create decorators for automatic event dispatching:

```python
from functools import wraps
from rhapsody_signal import EventDispatcher, Event
from typing import Type, Callable, Any

def dispatch_event(event_class: Type[Event], event_factory: Callable):
    """Decorator to automatically dispatch events after function execution"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            # Execute the function
            result = func(*args, **kwargs)
            
            # Create and dispatch event
            event = event_factory(result, *args, **kwargs)
            if event:
                # Get dispatcher from first argument (assuming it's self)
                if args and hasattr(args[0], 'dispatcher'):
                    args[0].dispatcher.dispatch(event)
            
            return result
        return wrapper
    return decorator

# Usage
class UserService:
    def __init__(self, dispatcher: EventDispatcher):
        self.dispatcher = dispatcher
    
    @dispatch_event(UserCreatedEvent, lambda result, *args, **kwargs: 
                   UserCreatedEvent(result, args[1] if len(args) > 1 else "unknown"))
    def create_user(self, username: str) -> str:
        return "user_123"

# The event will be dispatched automatically after create_user executes
```

## Configuration-Based Integration

### Environment-Based Configuration

Configure dispatchers based on environment variables:

```python
import os
from rhapsody_signal import EventDispatcher, InProcessBackend

def create_dispatcher_for_environment() -> EventDispatcher:
    """Create a dispatcher configured for the current environment"""
    env = os.getenv('ENVIRONMENT', 'development')
    
    if env == 'production':
        # Production configuration with multiple backends
        dispatcher = EventDispatcher()
        dispatcher.add_backend('primary', InProcessBackend())
        dispatcher.add_backend('audit', AuditBackend())
        dispatcher.add_backend('metrics', MetricsBackend())
    elif env == 'testing':
        # Testing configuration with mock backend
        dispatcher = EventDispatcher()
        dispatcher.add_backend('test', MockBackend())
    else:
        # Development configuration
        dispatcher = EventDispatcher()
        dispatcher.add_backend('dev', InProcessBackend())
        dispatcher.add_backend('debug', DebugBackend())
    
    return dispatcher

# Usage
dispatcher = create_dispatcher_for_environment()
```

### Configuration File Integration

Load dispatcher configuration from files:

```python
import yaml
from rhapsody_signal import EventDispatcher

def load_dispatcher_config(config_path: str) -> EventDispatcher:
    """Load dispatcher configuration from YAML file"""
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    dispatcher = EventDispatcher()
    
    # Configure backends based on config
    for backend_name, backend_config in config.get('backends', {}).items():
        backend_type = backend_config['type']
        
        if backend_type == 'in_process':
            backend = InProcessBackend()
        elif backend_type == 'redis':
            backend = RedisBackend(**backend_config.get('options', {}))
        elif backend_type == 'database':
            backend = DatabaseBackend(**backend_config.get('options', {}))
        else:
            raise ValueError(f"Unknown backend type: {backend_type}")
        
        dispatcher.add_backend(backend_name, backend)
    
    return dispatcher

# config/events.yaml
# backends:
#   default:
#     type: in_process
#   redis:
#     type: redis
#     options:
#       host: localhost
#       port: 6379
#   audit:
#     type: database
#     options:
#       connection_string: postgresql://user:pass@localhost/audit

# Usage
dispatcher = load_dispatcher_config('config/events.yaml')
```

## Testing Integration

### Mock Dispatcher for Testing

Create a mock dispatcher for testing:

```python
from rhapsody_signal import EventDispatcher, Event
from typing import List, Type

class MockEventDispatcher(EventDispatcher):
    """Mock event dispatcher for testing"""
    
    def __init__(self):
        super().__init__()
        self.dispatched_events: List[Event] = []
    
    def dispatch(self, event: Event) -> Event:
        """Record dispatched events for testing"""
        self.dispatched_events.append(event)
        return super().dispatch(event)
    
    def get_dispatched_events(self, event_type: Type[Event] = None) -> List[Event]:
        """Get all dispatched events, optionally filtered by type"""
        if event_type:
            return [e for e in self.dispatched_events if isinstance(e, event_type)]
        return self.dispatched_events.copy()
    
    def clear_events(self) -> None:
        """Clear all recorded events"""
        self.dispatched_events.clear()

# Usage in tests
def test_user_creation():
    mock_dispatcher = MockEventDispatcher()
    user_service = UserService(mock_dispatcher)
    
    # Create user
    user_id = user_service.create_user("john_doe", "john@example.com")
    
    # Assert event was dispatched
    events = mock_dispatcher.get_dispatched_events(UserCreatedEvent)
    assert len(events) == 1
    assert events[0].username == "john_doe"
```

## Complete Integration Example

Here's a complete example showing how to integrate event dispatchers in a typical application:

```python
# main.py
from rhapsody_signal import EventDispatcher
from services.user_service import UserService
from services.order_service import OrderService
from events import setup_event_listeners

def main():
    # Create and configure event dispatcher
    dispatcher = EventDispatcher()
    
    # Setup event listeners
    setup_event_listeners(dispatcher)
    
    # Create services with dispatcher
    user_service = UserService(dispatcher)
    order_service = OrderService(dispatcher)
    
    # Use services
    user_id = user_service.create_user("john_doe", "john@example.com")
    order_id = order_service.place_order(user_id, ["Item1", "Item2"])
    
    return user_id, order_id

# services/user_service.py
from rhapsody_signal import EventDispatcher, Event

class UserCreatedEvent(Event):
    def __init__(self, user_id: str, username: str):
        super().__init__()
        self.user_id = user_id
        self.username = username

class UserService:
    def __init__(self, dispatcher: EventDispatcher):
        self.dispatcher = dispatcher
    
    def create_user(self, username: str, email: str) -> str:
        # Create user logic
        user_id = self._generate_user_id()
        
        # Dispatch event
        event = UserCreatedEvent(user_id, username)
        self.dispatcher.dispatch(event)
        
        return user_id
    
    def _generate_user_id(self) -> str:
        return f"user_{int(time.time())}"

# events.py
from rhapsody_signal import EventDispatcher, EventSubscriberInterface

class UserNotificationSubscriber(EventSubscriberInterface):
    def get_subscribed_events(self) -> dict:
        return {
            UserCreatedEvent: [self.on_user_created]
        }
    
    def on_user_created(self, event: UserCreatedEvent):
        print(f"Welcome email sent to user {event.username}")

def setup_event_listeners(dispatcher: EventDispatcher):
    """Setup all event listeners"""
    subscriber = UserNotificationSubscriber()
    dispatcher.add_subscriber(subscriber)

if __name__ == "__main__":
    user_id, order_id = main()
    print(f"Created user: {user_id}, order: {order_id}")
```

## Best Practices

### Dispatcher Lifecycle
- Create dispatchers early in application startup
- Pass dispatchers to services that need them
- Consider using dependency injection containers
- Clean up dispatchers during application shutdown

### Error Handling
- Always handle exceptions in event listeners
- Use try-catch blocks around event dispatching
- Consider implementing retry logic for failed events
- Log all event dispatching errors

### Performance
- Use appropriate backends for your use case
- Consider async backends for non-critical events
- Monitor event processing performance
- Implement event batching when appropriate

## Next Steps

Now that you know how to use event dispatchers, learn about:

- [Dispatching Events](./04-dispatching-events.md) - How to send events to listeners
- [Subscribing to Events](./05-subscribing-to-events.md) - How to listen for and handle events
- [Creating Custom Backends](./06-creating-custom-backends.md) - How to implement custom backend implementations

