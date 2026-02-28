# Creating Events

Events are the core building blocks of the Rhapsody Signal framework. They represent something that happened in your application and can carry data to be processed by event listeners. This guide covers how to create and customize events.

## Basic Event Creation

The simplest way to create an event is to inherit from the base `Event` class:

```python
from rhapsody_signal import Event

class UserCreatedEvent(Event):
    """Event fired when a new user is created"""
    pass

# Create and dispatch the event
event = UserCreatedEvent()
dispatcher.dispatch(event)
```

## Events with Data

Events can carry data that listeners can access:

```python
from rhapsody_signal import Event

class UserCreatedEvent(Event):
    def __init__(self, user_id: str, username: str, email: str):
        super().__init__()
        self.user_id = user_id
        self.username = username
        self.email = email

# Create event with data
event = UserCreatedEvent("123", "john_doe", "john@example.com")
dispatcher.dispatch(event)
```

## Using Event Data Storage

The base `Event` class provides built-in data storage methods:

```python
from rhapsody_signal import Event

class OrderEvent(Event):
    def __init__(self, order_id: str):
        super().__init__()
        # Store data using the built-in data storage
        self.set_data('order_id', order_id)
        self.set_data('timestamp', datetime.now().isoformat())

# Access data
event = OrderEvent("ORD-123")
print(event.get_data('order_id'))      # "ORD-123"
print(event.get_data('timestamp'))     # Current timestamp
print(event.get_data('missing', 'N/A')) # "N/A" (default value)

# Get all data
all_data = event.data  # Returns a copy of all data
```

## Custom Event Methods

You can add custom methods to your events for additional functionality:

```python
from rhapsody_signal import Event
from datetime import datetime
from typing import Optional

class OrderShippedEvent(Event):
    def __init__(self, order_id: str, tracking_number: str, shipped_at: Optional[datetime] = None):
        super().__init__()
        self.order_id = order_id
        self.tracking_number = tracking_number
        self.shipped_at = shipped_at or datetime.now()
    
    @property
    def is_express_shipping(self) -> bool:
        """Check if this is express shipping based on tracking number"""
        return self.tracking_number.startswith('EXP')
    
    def get_shipping_time(self) -> str:
        """Get formatted shipping time"""
        return self.shipped_at.strftime('%Y-%m-%d %H:%M:%S')
    
    def add_note(self, note: str) -> None:
        """Add a note to the event"""
        self.set_data('notes', self.get_data('notes', []) + [note])

# Usage
event = OrderShippedEvent("ORD-123", "EXP-456-789")
print(event.is_express_shipping)  # True
print(event.get_shipping_time())   # Current time formatted
event.add_note("Handled with care")
```

## Event Propagation Control

Events support propagation control to stop further processing:

```python
from rhapsody_signal import Event

class PaymentProcessedEvent(Event):
    def __init__(self, payment_id: str, amount: float, status: str):
        super().__init__()
        self.payment_id = payment_id
        self.amount = amount
        self.status = status

# In a listener
def payment_logger(event: PaymentProcessedEvent):
    print(f"Payment {event.payment_id} processed: ${event.amount}")
    
    # Stop propagation if payment failed
    if event.status == 'failed':
        event.stop_propagation()

# Check if propagation was stopped
def payment_notifier(event: PaymentProcessedEvent):
    if event.is_propagation_stopped():
        print("Propagation stopped, skipping notification")
        return
    
    # Send notification only if propagation wasn't stopped
    send_notification(event)
```

## Generic Events

For simple use cases, you can use the `GenericEvent` class:

```python
from rhapsody_signal import GenericEvent

# Create a generic event with data
event = GenericEvent({
    'type': 'user_action',
    'action': 'login',
    'user_id': '123',
    'ip_address': '192.168.1.1'
})

# Access data
action_type = event.get_data('type')  # 'user_action'
action = event.get_data('action')     # 'login'
```

## Event Validation

You can add validation logic to your events:

```python
from rhapsody_signal import Event
from typing import Optional

class EmailSentEvent(Event):
    def __init__(self, to_email: str, subject: str, template: str):
        super().__init__()
        
        # Validate email format
        if not self._is_valid_email(to_email):
            raise ValueError(f"Invalid email address: {to_email}")
        
        # Validate template exists
        if not self._is_valid_template(template):
            raise ValueError(f"Invalid template: {template}")
        
        self.to_email = to_email
        self.subject = subject
        self.template = template
    
    def _is_valid_email(self, email: str) -> bool:
        """Simple email validation"""
        return '@' in email and '.' in email
    
    def _is_valid_template(self, template: str) -> bool:
        """Validate template name"""
        valid_templates = ['welcome', 'password_reset', 'notification']
        return template in valid_templates

# This will raise an error
try:
    event = EmailSentEvent("invalid-email", "Subject", "welcome")
except ValueError as e:
    print(f"Validation error: {e}")
```

## Event Inheritance

You can create event hierarchies for related events:

```python
from rhapsody_signal import Event

class BaseUserEvent(Event):
    """Base class for all user-related events"""
    def __init__(self, user_id: str):
        super().__init__()
        self.user_id = user_id
        self.timestamp = datetime.now()

class UserCreatedEvent(BaseUserEvent):
    """Event fired when a user is created"""
    def __init__(self, user_id: str, username: str, email: str):
        super().__init__(user_id)
        self.username = username
        self.email = email

class UserUpdatedEvent(BaseUserEvent):
    """Event fired when a user is updated"""
    def __init__(self, user_id: str, updated_fields: dict):
        super().__init__(user_id)
        self.updated_fields = updated_fields

class UserDeletedEvent(BaseUserEvent):
    """Event fired when a user is deleted"""
    def __init__(self, user_id: str, deleted_by: str):
        super().__init__(user_id)
        self.deleted_by = deleted_by
```

## Event Serialization

Events can be made serializable for storage or transmission:

```python
from rhapsody_signal import Event
import json
from datetime import datetime

class SerializableEvent(Event):
    def __init__(self, event_type: str, **kwargs):
        super().__init__()
        self.event_type = event_type
        self.timestamp = datetime.now().isoformat()
        
        # Store all additional kwargs
        for key, value in kwargs.items():
            self.set_data(key, value)
    
    def to_dict(self) -> dict:
        """Convert event to dictionary for serialization"""
        return {
            'event_type': self.event_type,
            'timestamp': self.timestamp,
            'data': self.data
        }
    
    def to_json(self) -> str:
        """Convert event to JSON string"""
        return json.dumps(self.to_dict())
    
    @classmethod
    def from_dict(cls, data: dict) -> 'SerializableEvent':
        """Create event from dictionary"""
        event = cls(data['event_type'])
        event.timestamp = data['timestamp']
        for key, value in data['data'].items():
            event.set_data(key, value)
        return event

# Usage
event = SerializableEvent('user_action', action='login', user_id='123')
json_data = event.to_json()

# Recreate event from JSON
recreated_event = SerializableEvent.from_dict(json.loads(json_data))
```

## Best Practices

### Event Naming
- Use descriptive names ending with "Event"
- Use past tense for events that have already happened
- Be specific about what the event represents

```python
# Good names
class UserLoggedInEvent(Event): pass
class OrderStatusChangedEvent(Event): pass
class PaymentProcessedEvent(Event): pass

# Avoid generic names
class Event(Event): pass  # Too generic
class UserEvent(Event): pass  # Not specific enough
```

### Data Design
- Keep events focused on a single concern
- Include only necessary data
- Use appropriate data types
- Consider immutability for critical events

### Error Handling
- Validate data in event constructors
- Use meaningful error messages
- Consider using custom exception types

## Complete Example

Here's a complete example showing various event types:

```python
from rhapsody_signal import Event, GenericEvent
from datetime import datetime
from typing import Optional, Dict, Any
import uuid

# Base event with common functionality
class BaseEvent(Event):
    def __init__(self, event_id: Optional[str] = None):
        super().__init__()
        self.event_id = event_id or str(uuid.uuid4())
        self.timestamp = datetime.now()
        self.set_data('created_at', self.timestamp.isoformat())

# Domain-specific events
class UserRegisteredEvent(BaseEvent):
    def __init__(self, username: str, email: str, **kwargs):
        super().__init__(**kwargs)
        self.username = username
        self.email = email
        self.set_data('user_type', 'registered')

class OrderPlacedEvent(BaseEvent):
    def __init__(self, order_id: str, customer_id: str, items: list, total: float):
        super().__init__()
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items
        self.total = total
        
        # Add metadata
        self.set_data('item_count', len(items))
        self.set_data('currency', 'USD')

# Generic event for flexible use
class SystemEvent(GenericEvent):
    def __init__(self, event_type: str, severity: str = 'info', **data):
        super().__init__({
            'event_type': event_type,
            'severity': severity,
            **data
        })

# Usage examples
user_event = UserRegisteredEvent("john_doe", "john@example.com")
order_event = OrderPlacedEvent("ORD-123", "CUST-456", ["Item1", "Item2"], 99.99)
system_event = SystemEvent("database_backup", "info", backup_size="1.2GB", duration="5m")

# Dispatch events
dispatcher.dispatch(user_event)
dispatcher.dispatch(order_event)
dispatcher.dispatch(system_event)
```

## Next Steps

Now that you know how to create events, learn about:

- [Using Event Dispatchers](./03-using-event-dispatchers.md) - How to integrate events into your code
- [Dispatching Events](./04-dispatching-events.md) - How to send events to listeners
- [Subscribing to Events](./05-subscribing-to-events.md) - How to listen for and handle events

