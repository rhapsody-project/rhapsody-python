# Rhapsody Signal Documentation

Welcome to the comprehensive documentation for Rhapsody Signal, a Python event dispatcher framework inspired by Symfony's EventDispatcher component.

## What is Rhapsody Signal?

Rhapsody Signal is a flexible, extensible event dispatching framework that allows your application components to communicate with each other through events. It provides a clean, type-safe interface for event management while supporting multiple backend implementations.

## Key Features

- **Event Dispatching**: Dispatch events to registered listeners
- **Event Subscribers**: Register subscribers that listen to specific events
- **Backend Flexibility**: Support for different event subscriber backends
- **Default In-Process Backend**: Fast, synchronous event dispatching within Python code
- **Type Safety**: Full type hints and support for Python 3.8+
- **Extensible**: Easy to extend with custom backends and event types
- **Framework Integration**: Works seamlessly with Flask, FastAPI, and other Python frameworks

## Quick Navigation

### Core Concepts
- [Creating an Event Dispatcher](./01-creating-event-dispatcher.md)
- [Creating Events](./02-creating-events.md)
- [Using Event Dispatchers](./03-using-event-dispatchers.md)
- [Dispatching Events](./04-dispatching-events.md)
- [Subscribing to Events](./05-subscribing-to-events.md)

### Advanced Topics
- [Creating Custom Backends](./06-creating-custom-backends.md)
- [Framework Integration](./07-framework-integration.md)
- [Best Practices](./08-best-practices.md)

### Examples
- [Standard Python Examples](./examples/standard-python.md)
- [Flask Integration Examples](./examples/flask-integration.md)
- [FastAPI Integration Examples](./examples/fastapi-integration.md)

## Installation

```bash
pip install rhapsody-signal
```

## Quick Start

```python
from rhapsody_signal import EventDispatcher, Event, EventSubscriberInterface

# Create an event dispatcher
dispatcher = EventDispatcher()

# Define an event
class UserCreatedEvent(Event):
    def __init__(self, user_id: str, username: str):
        super().__init__()
        self.user_id = user_id
        self.username = username

# Create an event subscriber
class UserNotificationSubscriber(EventSubscriberInterface):
    def get_subscribed_events(self) -> dict:
        return {
            UserCreatedEvent: [self.on_user_created]
        }
    
    def on_user_created(self, event: UserCreatedEvent):
        print(f"User {event.username} created with ID {event.user_id}")

# Register the subscriber
subscriber = UserNotificationSubscriber()
dispatcher.add_subscriber(subscriber)

# Dispatch an event
event = UserCreatedEvent("123", "john_doe")
dispatcher.dispatch(event)
```

## Architecture Overview

Rhapsody Signal is built around several core components:

1. **Event**: Base class for all events with data storage and propagation control
2. **EventDispatcher**: Central component that manages event dispatching and listener registration
3. **EventSubscriberInterface**: Interface for classes that want to listen to specific events
4. **BackendInterface**: Abstract interface for different event dispatching implementations
5. **InProcessBackend**: Default backend for synchronous, in-process event dispatching

The framework is designed to be extensible, allowing you to implement custom backends for different use cases such as:
- Message queues (Redis, RabbitMQ, etc.)
- Database-backed event stores
- External event brokers
- Asynchronous processing

## Getting Help

- **Issues**: Report bugs or request features on [GitHub](https://github.com/rhapsody/rhapsody-signal/issues)
- **Documentation**: This documentation covers all major use cases and examples
- **Examples**: Check the examples directory for working code samples
- **Tests**: The test suite provides additional usage examples

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request or open an issue for discussion.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

