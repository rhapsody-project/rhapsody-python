# Rhapsody Signal

A Python event dispatcher framework inspired by Symfony's EventDispatcher component, designed to provide flexible event-driven communication between application components.

## Features

- **Event Dispatching**: Dispatch events to registered listeners
- **Event Subscribers**: Register subscribers that listen to specific events
- **Backend Flexibility**: Support for different event subscriber backends
- **Default In-Process Backend**: Fast, synchronous event dispatching within Python code
- **Type Safety**: Full type hints and support for Python 3.8+
- **Extensible**: Easy to extend with custom backends and event types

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

## Core Concepts

### Events

Events are objects that represent something that happened in your application. They can carry data and are dispatched to notify listeners.

```python
from rhapsody_signal import Event

class OrderShippedEvent(Event):
    def __init__(self, order_id: str, tracking_number: str):
        super().__init__()
        self.order_id = order_id
        self.tracking_number = tracking_number
```

### Event Dispatcher

The EventDispatcher is the central component that manages event dispatching and listener registration.

```python
from rhapsody_signal import EventDispatcher

dispatcher = EventDispatcher()
```

### Event Subscribers

Event subscribers are classes that implement the `EventSubscriberInterface` and define which events they want to listen to.

```python
from rhapsody_signal import EventSubscriberInterface

class EmailNotificationSubscriber(EventSubscriberInterface):
    def get_subscribed_events(self) -> dict:
        return {
            OrderShippedEvent: [self.send_shipping_notification]
        }
    
    def send_shipping_notification(self, event: OrderShippedEvent):
        # Send email notification
        pass
```

### Manual Listener Registration

You can also register individual listeners manually:

```python
def log_order_shipped(event: OrderShippedEvent):
    print(f"Order {event.order_id} shipped with tracking {event.tracking_number}")

dispatcher.add_listener(OrderShippedEvent, log_order_shipped)
```

## Backend Support

Rhapsody Signal is designed to support different event subscriber backends. The default backend provides fast, in-process event dispatching, but you can extend it to support:

- Message queues (Redis, RabbitMQ, etc.)
- Database-backed event stores
- External event brokers
- Asynchronous processing

## API Reference

### EventDispatcher

- `add_listener(event_class, listener, priority=0)`: Add a listener for a specific event
- `remove_listener(event_class, listener)`: Remove a listener
- `add_subscriber(subscriber)`: Add an event subscriber
- `remove_subscriber(subscriber)`: Remove an event subscriber
- `dispatch(event)`: Dispatch an event to all registered listeners
- `has_listeners(event_class)`: Check if an event has any listeners
- `get_listeners(event_class)`: Get all listeners for an event

### Event

- Base class for all events
- Provides propagation control methods
- Can be extended with custom data and behavior

### EventSubscriberInterface

- Interface that event subscribers must implement
- `get_subscribed_events()`: Return a mapping of event classes to listener methods

## Development

### Running Tests

```bash
# Run all tests
python -m pytest rhapsody_signal/tests/ -v

# Run tests with coverage
python -m pytest rhapsody_signal/tests/ -v --cov=rhapsody_signal --cov-report=html

# Run specific test file
python -m pytest rhapsody_signal/tests/test_event_dispatcher.py -v
```

### Development Setup

```bash
# Install in development mode
pip install -e .

# Install development dependencies
pip install -e .[dev]

# Run development setup script
python setup_dev.py --all
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

Inspired by Symfony's EventDispatcher component and adapted for Python with additional flexibility for different backend implementations.
