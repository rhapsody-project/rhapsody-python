# Subscribing to Events

This guide covers how to subscribe to and handle events in the Rhapsody Signal framework. You'll learn about event subscribers, listeners, priority management, and best practices for event handling.

## Event Subscribers

Event subscribers are classes that implement the `EventSubscriberInterface` and define which events they want to listen to.

### Basic Event Subscriber

```python
from rhapsody_signal import EventSubscriberInterface, Event

class UserCreatedEvent(Event):
    def __init__(self, user_id: str, username: str):
        super().__init__()
        self.user_id = user_id
        self.username = username

class UserNotificationSubscriber(EventSubscriberInterface):
    def get_subscribed_events(self) -> dict:
        """Return a mapping of event classes to listener methods"""
        return {
            UserCreatedEvent: [self.on_user_created]
        }
    
    def on_user_created(self, event: UserCreatedEvent):
        """Handle user created event"""
        print(f"Welcome email sent to user {event.username}")

# Register the subscriber
dispatcher = EventDispatcher()
subscriber = UserNotificationSubscriber()
dispatcher.add_subscriber(subscriber)
```

### Multiple Event Subscriptions

A single subscriber can listen to multiple event types:

```python
from rhapsody_signal import EventSubscriberInterface, Event

class UserCreatedEvent(Event):
    def __init__(self, user_id: str, username: str):
        super().__init__()
        self.user_id = user_id
        self.username = username

class UserUpdatedEvent(Event):
    def __init__(self, user_id: str, updated_fields: dict):
        super().__init__()
        self.user_id = user_id
        self.updated_fields = updated_fields

class UserDeletedEvent(Event):
    def __init__(self, user_id: str, deleted_by: str):
        super().__init__()
        self.user_id = user_id
        self.deleted_by = deleted_by

class UserEventSubscriber(EventSubscriberInterface):
    def get_subscribed_events(self) -> dict:
        return {
            UserCreatedEvent: [self.on_user_created],
            UserUpdatedEvent: [self.on_user_updated],
            UserDeletedEvent: [self.on_user_deleted]
        }
    
    def on_user_created(self, event: UserCreatedEvent):
        print(f"User {event.username} created with ID {event.user_id}")
        self.send_welcome_email(event.username, event.user_id)
    
    def on_user_updated(self, event: UserUpdatedEvent):
        print(f"User {event.user_id} updated: {event.updated_fields}")
        self.send_update_notification(event.user_id, event.updated_fields)
    
    def on_user_deleted(self, event: UserDeletedEvent):
        print(f"User {event.user_id} deleted by {event.deleted_by}")
        self.cleanup_user_data(event.user_id)
    
    def send_welcome_email(self, username: str, user_id: str):
        # Email sending logic
        pass
    
    def send_update_notification(self, user_id: str, updated_fields: dict):
        # Notification logic
        pass
    
    def cleanup_user_data(self, user_id: str):
        # Cleanup logic
        pass
```

## Individual Event Listeners

You can also register individual functions as event listeners:

```python
from rhapsody_signal import EventDispatcher, Event

class OrderPlacedEvent(Event):
    def __init__(self, order_id: str, customer_id: str, total: float):
        super().__init__()
        self.order_id = order_id
        self.customer_id = customer_id
        self.total = total

# Define listener functions
def log_order_placed(event: OrderPlacedEvent):
    """Log order placement"""
    print(f"Order {event.order_id} placed by customer {event.customer_id} for ${event.total}")

def send_order_confirmation(event: OrderPlacedEvent):
    """Send order confirmation email"""
    print(f"Order confirmation sent for order {event.order_id}")

def update_inventory(event: OrderPlacedEvent):
    """Update inventory levels"""
    print(f"Inventory updated for order {event.order_id}")

# Register listeners
dispatcher = EventDispatcher()
dispatcher.add_listener(OrderPlacedEvent, log_order_placed)
dispatcher.add_listener(OrderPlacedEvent, send_order_confirmation)
dispatcher.add_listener(OrderPlacedEvent, update_inventory)

# Dispatch event
event = OrderPlacedEvent("ORD-123", "CUST-456", 99.99)
dispatcher.dispatch(event)
```

## Listener Priority Management

You can control the order in which listeners are executed using priorities:

```python
from rhapsody_signal import EventDispatcher, Event

class PaymentProcessedEvent(Event):
    def __init__(self, payment_id: str, amount: float, status: str):
        super().__init__()
        self.payment_id = payment_id
        self.amount = amount
        self.status = status

# High priority listener (executes first)
def validate_payment(event: PaymentProcessedEvent):
    """Validate payment before processing"""
    print(f"Validating payment {event.payment_id}")
    if event.status != 'completed':
        event.stop_propagation()

# Medium priority listener
def process_payment(event: PaymentProcessedEvent):
    """Process the payment"""
    if not event.is_propagation_stopped():
        print(f"Processing payment {event.payment_id}")

# Low priority listener (executes last)
def log_payment(event: PaymentProcessedEvent):
    """Log payment details"""
    print(f"Payment {event.payment_id} logged")

# Register listeners with priorities
dispatcher = EventDispatcher()
dispatcher.add_listener(PaymentProcessedEvent, validate_payment, priority=100)  # High priority
dispatcher.add_listener(PaymentProcessedEvent, process_payment, priority=50)   # Medium priority
dispatcher.add_listener(PaymentProcessedEvent, log_payment, priority=10)       # Low priority

# Dispatch event
event = PaymentProcessedEvent("PAY-123", 99.99, "completed")
dispatcher.dispatch(event)
# Output: Validating payment PAY-123
#         Processing payment PAY-123
#         Payment PAY-123 logged
```

## Event Propagation Control

### Stopping Event Propagation

Listeners can stop event propagation to prevent other listeners from executing:

```python
from rhapsody_signal import EventDispatcher, Event

class SecurityEvent(Event):
    def __init__(self, user_id: str, action: str, ip_address: str):
        super().__init__()
        self.user_id = user_id
        self.action = action
        self.ip_address = ip_address

def security_check(event: SecurityEvent):
    """Check if action is allowed"""
    if event.ip_address == "192.168.1.100":  # Blocked IP
        print(f"Blocked action {event.action} from IP {event.ip_address}")
        event.stop_propagation()
        return
    
    print(f"Security check passed for {event.action}")

def log_action(event: SecurityEvent):
    """Log the action"""
    if not event.is_propagation_stopped():
        print(f"Action {event.action} logged for user {event.user_id}")

def notify_admin(event: SecurityEvent):
    """Notify admin of suspicious activity"""
    if not event.is_propagation_stopped():
        print(f"Admin notified of {event.action}")

# Register listeners
dispatcher = EventDispatcher()
dispatcher.add_listener(SecurityEvent, security_check, priority=100)
dispatcher.add_listener(SecurityEvent, log_action, priority=50)
dispatcher.add_listener(SecurityEvent, notify_admin, priority=10)

# Test with blocked IP
event = SecurityEvent("user123", "login", "192.168.1.100")
dispatcher.dispatch(event)
# Output: Blocked action login from IP 192.168.1.100
#         (log_action and notify_admin won't execute)

# Test with allowed IP
event = SecurityEvent("user123", "login", "192.168.1.101")
dispatcher.dispatch(event)
# Output: Security check passed for login
#         Action login logged for user user123
#         Admin notified of login
```

## Conditional Event Handling

### Conditional Listener Execution

Listeners can implement conditional logic based on event data:

```python
from rhapsody_signal import EventDispatcher, Event

class UserActionEvent(Event):
    def __init__(self, user_id: str, action: str, user_type: str):
        super().__init__()
        self.user_id = user_id
        self.action = action
        self.user_type = user_type

def premium_user_handler(event: UserActionEvent):
    """Handle events for premium users only"""
    if event.user_type == 'premium':
        print(f"Premium feature activated for user {event.user_id}")
        # Premium user logic
    else:
        print(f"Premium feature not available for user {event.user_id}")

def admin_action_handler(event: UserActionEvent):
    """Handle admin actions"""
    if event.action in ['delete_user', 'modify_permissions']:
        print(f"Admin action {event.action} performed by {event.user_id}")
        # Admin action logic

def general_action_handler(event: UserActionEvent):
    """Handle general user actions"""
    print(f"General action {event.action} by user {event.user_id}")

# Register listeners
dispatcher = EventDispatcher()
dispatcher.add_listener(UserActionEvent, premium_user_handler)
dispatcher.add_listener(UserActionEvent, admin_action_handler)
dispatcher.add_listener(UserActionEvent, general_action_handler)

# Test different user types and actions
events = [
    UserActionEvent("user1", "login", "premium"),
    UserActionEvent("user2", "login", "standard"),
    UserActionEvent("admin1", "delete_user", "admin"),
    UserActionEvent("user3", "view_profile", "standard")
]

for event in events:
    print(f"\nProcessing {event.action} for {event.user_type} user:")
    dispatcher.dispatch(event)
```

## Error Handling in Event Listeners

### Exception Handling

Always handle exceptions in your event listeners to prevent them from affecting other listeners:

```python
from rhapsody_signal import EventDispatcher, Event
import logging

logger = logging.getLogger(__name__)

class DataProcessingEvent(Event):
    def __init__(self, data_id: str, data_size: int):
        super().__init__()
        self.data_id = data_id
        self.data_size = data_size

def safe_data_processor(event: DataProcessingEvent):
    """Safely process data with error handling"""
    try:
        # Data processing logic
        result = process_data(event.data_id, event.data_size)
        print(f"Data {event.data_id} processed successfully: {result}")
    except Exception as e:
        logger.error(f"Error processing data {event.data_id}: {e}")
        # Don't re-raise - let other listeners continue

def data_logger(event: DataProcessingEvent):
    """Log data processing events"""
    try:
        logger.info(f"Data processing event: {event.data_id}, size: {event.data_size}")
    except Exception as e:
        logger.error(f"Error in data logger: {e}")

def data_metrics(event: DataProcessingEvent):
    """Update metrics for data processing"""
    try:
        update_processing_metrics(event.data_id, event.data_size)
    except Exception as e:
        logger.error(f"Error updating metrics: {e}")

# Register listeners
dispatcher = EventDispatcher()
dispatcher.add_listener(DataProcessingEvent, safe_data_processor)
dispatcher.add_listener(DataProcessingEvent, data_logger)
dispatcher.add_listener(DataProcessingEvent, data_metrics)

# Dispatch event
event = DataProcessingEvent("DATA-123", 1024)
dispatcher.dispatch(event)
```

### Error Event Dispatching

Dispatch error events when listeners fail:

```python
from rhapsody_signal import EventDispatcher, Event
from datetime import datetime

class ListenerErrorEvent(Event):
    def __init__(self, original_event: Event, listener_name: str, error: Exception):
        super().__init__()
        self.original_event = original_event
        self.listener_name = listener_name
        self.error = error
        self.timestamp = datetime.now()

def safe_dispatch_with_error_events(dispatcher: EventDispatcher, event: Event):
    """Dispatch event and handle listener errors"""
    listeners = dispatcher.get_listeners(event.__class__)
    
    for listener in listeners:
        try:
            listener(event)
        except Exception as e:
            # Dispatch error event
            error_event = ListenerErrorEvent(event, listener.__name__, e)
            try:
                dispatcher.dispatch(error_event)
            except Exception as error_e:
                print(f"Failed to dispatch error event: {error_e}")

# Error event handler
def error_logger(event: ListenerErrorEvent):
    """Log listener errors"""
    print(f"Listener {event.listener_name} failed for event {event.original_event.__class__.__name__}")
    print(f"Error: {event.error}")
    print(f"Timestamp: {event.timestamp}")

# Register error handler
dispatcher.add_listener(ListenerErrorEvent, error_logger)

# Use safe dispatch
safe_dispatch_with_error_events(dispatcher, event)
```

## Advanced Event Subscriber Patterns

### Service-Based Subscribers

Create subscribers that integrate with your application services:

```python
from rhapsody_signal import EventSubscriberInterface, Event
from typing import Dict, Any

class EmailService:
    def send_email(self, to: str, subject: str, body: str) -> bool:
        # Email sending logic
        print(f"Email sent to {to}: {subject}")
        return True

class NotificationService:
    def send_notification(self, user_id: str, message: str) -> bool:
        # Notification logic
        print(f"Notification sent to user {user_id}: {message}")
        return True

class UserEventSubscriber(EventSubscriberInterface):
    def __init__(self, email_service: EmailService, notification_service: NotificationService):
        self.email_service = email_service
        self.notification_service = notification_service
    
    def get_subscribed_events(self) -> dict:
        return {
            UserCreatedEvent: [self.on_user_created],
            UserUpdatedEvent: [self.on_user_updated]
        }
    
    def on_user_created(self, event: UserCreatedEvent):
        """Send welcome email and notification"""
        # Send welcome email
        self.email_service.send_email(
            event.email,
            "Welcome to our platform!",
            f"Hello {event.username}, welcome to our platform!"
        )
        
        # Send notification
        self.notification_service.send_notification(
            event.user_id,
            "Welcome! Your account has been created successfully."
        )
    
    def on_user_updated(self, event: UserUpdatedEvent):
        """Notify user of profile updates"""
        if 'email' in event.updated_fields:
            self.email_service.send_email(
                event.updated_fields['email'],
                "Profile Updated",
                "Your profile has been updated successfully."
            )

# Setup services and subscriber
email_service = EmailService()
notification_service = NotificationService()
subscriber = UserEventSubscriber(email_service, notification_service)

# Register subscriber
dispatcher.add_subscriber(subscriber)
```

### Configuration-Driven Subscribers

Create subscribers that can be configured externally:

```python
from rhapsody_signal import EventSubscriberInterface, Event
from typing import Dict, List, Any
import yaml

class ConfigurableEventSubscriber(EventSubscriberInterface):
    def __init__(self, config_path: str):
        self.config = self._load_config(config_path)
        self.event_handlers = self._setup_handlers()
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load subscriber configuration from YAML file"""
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    
    def _setup_handlers(self) -> Dict[str, List[callable]]:
        """Setup event handlers based on configuration"""
        handlers = {}
        
        for event_config in self.config.get('events', []):
            event_type = event_config['type']
            actions = event_config.get('actions', [])
            
            if event_type not in handlers:
                handlers[event_type] = []
            
            for action in actions:
                handler = self._create_handler(action)
                if handler:
                    handlers[event_type].append(handler)
        
        return handlers
    
    def _create_handler(self, action_config: Dict[str, Any]) -> callable:
        """Create a handler function based on action configuration"""
        action_type = action_config['type']
        
        if action_type == 'email':
            return lambda event: self._send_email(event, action_config)
        elif action_type == 'notification':
            return lambda event: self._send_notification(event, action_config)
        elif action_type == 'log':
            return lambda event: self._log_event(event, action_config)
        else:
            return None
    
    def get_subscribed_events(self) -> dict:
        """Return configured event subscriptions"""
        return self.event_handlers
    
    def _send_email(self, event: Event, config: Dict[str, Any]):
        """Send email based on configuration"""
        template = config.get('template', 'default')
        subject = config.get('subject', 'Event Notification')
        
        print(f"Email sent using template '{template}': {subject}")
    
    def _send_notification(self, event: Event, config: Dict[str, Any]):
        """Send notification based on configuration"""
        channel = config.get('channel', 'push')
        message = config.get('message', 'Event occurred')
        
        print(f"Notification sent via {channel}: {message}")
    
    def _log_event(self, event: Event, config: Dict[str, Any]):
        """Log event based on configuration"""
        level = config.get('level', 'info')
        format_template = config.get('format', '{event_type}: {timestamp}')
        
        print(f"Event logged at {level} level: {format_template}")

# Configuration file: subscriber_config.yaml
# events:
#   - type: UserCreatedEvent
#     actions:
#       - type: email
#         template: welcome
#         subject: Welcome to our platform
#       - type: notification
#         channel: push
#         message: Welcome! Your account has been created
#       - type: log
#         level: info
#         format: User created: {username} at {timestamp}
#   
#   - type: UserUpdatedEvent
#     actions:
#       - type: email
#         template: profile_updated
#         subject: Profile Updated
#       - type: log
#         level: info

# Usage
subscriber = ConfigurableEventSubscriber('subscriber_config.yaml')
dispatcher.add_subscriber(subscriber)
```

## Testing Event Subscribers

### Mock Event Subscribers

Create mock subscribers for testing:

```python
from rhapsody_signal import EventSubscriberInterface, Event
from typing import List, Type

class MockEventSubscriber(EventSubscriberInterface):
    def __init__(self):
        self.received_events: List[Event] = []
        self.event_counts: Dict[Type[Event], int] = {}
    
    def get_subscribed_events(self) -> dict:
        """Subscribe to all events for testing"""
        return {
            Event: [self.on_any_event]
        }
    
    def on_any_event(self, event: Event):
        """Record all received events"""
        self.received_events.append(event)
        
        event_type = event.__class__
        self.event_counts[event_type] = self.event_counts.get(event_type, 0) + 1
    
    def get_events_by_type(self, event_type: Type[Event]) -> List[Event]:
        """Get all events of a specific type"""
        return [e for e in self.received_events if isinstance(e, event_type)]
    
    def get_event_count(self, event_type: Type[Event]) -> int:
        """Get count of events of a specific type"""
        return self.event_counts.get(event_type, 0)
    
    def clear_events(self) -> None:
        """Clear all recorded events"""
        self.received_events.clear()
        self.event_counts.clear()

# Usage in tests
def test_user_creation_events():
    mock_subscriber = MockEventSubscriber()
    dispatcher.add_subscriber(mock_subscriber)
    
    # Create and dispatch events
    user_event = UserCreatedEvent("123", "john_doe")
    dispatcher.dispatch(user_event)
    
    # Assert events were received
    assert mock_subscriber.get_event_count(UserCreatedEvent) == 1
    assert len(mock_subscriber.get_events_by_type(UserCreatedEvent)) == 1
    
    # Check event data
    received_event = mock_subscriber.get_events_by_type(UserCreatedEvent)[0]
    assert received_event.username == "john_doe"
    assert received_event.user_id == "123"
```

## Complete Example

Here's a complete example showing comprehensive event subscription:

```python
from rhapsody_signal import EventDispatcher, Event, EventSubscriberInterface
from typing import Dict, List, Any
import logging
import time

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Event classes
class UserCreatedEvent(Event):
    def __init__(self, user_id: str, username: str, email: str):
        super().__init__()
        self.user_id = user_id
        self.username = username
        self.email = email

class UserUpdatedEvent(Event):
    def __init__(self, user_id: str, updated_fields: Dict[str, Any]):
        super().__init__()
        self.user_id = user_id
        self.updated_fields = updated_fields

class UserDeletedEvent(Event):
    def __init__(self, user_id: str, deleted_by: str):
        super().__init__()
        self.user_id = user_id
        self.deleted_by = deleted_by

# Service classes
class EmailService:
    def send_email(self, to: str, subject: str, body: str) -> bool:
        logger.info(f"Email sent to {to}: {subject}")
        return True

class NotificationService:
    def send_push_notification(self, user_id: str, message: str) -> bool:
        logger.info(f"Push notification sent to user {user_id}: {message}")
        return True

class AuditService:
    def log_action(self, user_id: str, action: str, details: Dict[str, Any]) -> None:
        logger.info(f"Audit log: User {user_id} performed {action}: {details}")

# Event subscribers
class UserNotificationSubscriber(EventSubscriberInterface):
    def __init__(self, email_service: EmailService, notification_service: NotificationService):
        self.email_service = email_service
        self.notification_service = notification_service
    
    def get_subscribed_events(self) -> dict:
        return {
            UserCreatedEvent: [self.on_user_created],
            UserUpdatedEvent: [self.on_user_updated]
        }
    
    def on_user_created(self, event: UserCreatedEvent):
        """Handle user creation events"""
        try:
            # Send welcome email
            self.email_service.send_email(
                event.email,
                "Welcome to our platform!",
                f"Hello {event.username}, welcome to our platform!"
            )
            
            # Send push notification
            self.notification_service.send_push_notification(
                event.user_id,
                "Welcome! Your account has been created successfully."
            )
            
            logger.info(f"User {event.username} welcome notifications sent")
            
        except Exception as e:
            logger.error(f"Error sending welcome notifications for user {event.username}: {e}")
    
    def on_user_updated(self, event: UserUpdatedEvent):
        """Handle user update events"""
        try:
            if 'email' in event.updated_fields:
                self.email_service.send_email(
                    event.updated_fields['email'],
                    "Profile Updated",
                    "Your profile has been updated successfully."
                )
            
            logger.info(f"User {event.user_id} update notifications sent")
            
        except Exception as e:
            logger.error(f"Error sending update notifications for user {event.user_id}: {e}")

class UserAuditSubscriber(EventSubscriberInterface):
    def __init__(self, audit_service: AuditService):
        self.audit_service = audit_service
    
    def get_subscribed_events(self) -> dict:
        return {
            UserCreatedEvent: [self.on_user_created],
            UserUpdatedEvent: [self.on_user_updated],
            UserDeletedEvent: [self.on_user_deleted]
        }
    
    def on_user_created(self, event: UserCreatedEvent):
        """Audit user creation"""
        self.audit_service.log_action(
            event.user_id,
            'user_created',
            {'username': event.username, 'email': event.email}
        )
    
    def on_user_updated(self, event: UserUpdatedEvent):
        """Audit user updates"""
        self.audit_service.log_action(
            event.user_id,
            'user_updated',
            {'updated_fields': event.updated_fields}
        )
    
    def on_user_deleted(self, event: UserDeletedEvent):
        """Audit user deletion"""
        self.audit_service.log_action(
            event.user_id,
            'user_deleted',
            {'deleted_by': event.deleted_by}
        )

# Individual event listeners
def user_activity_logger(event: Event):
    """Log all user-related activities"""
    logger.info(f"User activity: {event.__class__.__name__} for user {getattr(event, 'user_id', 'unknown')}")

def user_metrics_collector(event: Event):
    """Collect metrics for user actions"""
    event_type = event.__class__.__name__
    user_id = getattr(event, 'user_id', 'unknown')
    logger.info(f"Metrics collected: {event_type} for user {user_id}")

# Main application
def main():
    # Create services
    email_service = EmailService()
    notification_service = NotificationService()
    audit_service = AuditService()
    
    # Create event dispatcher
    dispatcher = EventDispatcher()
    
    # Create and register subscribers
    notification_subscriber = UserNotificationSubscriber(email_service, notification_service)
    audit_subscriber = UserAuditSubscriber(audit_service)
    
    dispatcher.add_subscriber(notification_subscriber)
    dispatcher.add_subscriber(audit_subscriber)
    
    # Register individual listeners
    dispatcher.add_listener(UserCreatedEvent, user_activity_logger)
    dispatcher.add_listener(UserUpdatedEvent, user_activity_logger)
    dispatcher.add_listener(UserDeletedEvent, user_activity_logger)
    
    dispatcher.add_listener(UserCreatedEvent, user_metrics_collector)
    dispatcher.add_listener(UserUpdatedEvent, user_metrics_collector)
    dispatcher.add_listener(UserDeletedEvent, user_metrics_collector)
    
    # Create and dispatch events
    events = [
        UserCreatedEvent("user_123", "john_doe", "john@example.com"),
        UserUpdatedEvent("user_123", {"email": "john.doe@example.com"}),
        UserDeletedEvent("user_123", "admin_user")
    ]
    
    for event in events:
        logger.info(f"\n--- Dispatching {event.__class__.__name__} ---")
        dispatcher.dispatch(event)
        time.sleep(0.1)  # Small delay for logging clarity

if __name__ == "__main__":
    main()
```

## Best Practices

### Event Subscriber Design
- Keep subscribers focused on a single responsibility
- Use dependency injection for services
- Implement proper error handling
- Consider using configuration files for complex subscribers

### Listener Implementation
- Always handle exceptions gracefully
- Use appropriate logging levels
- Implement idempotent operations when possible
- Consider performance implications of listener operations

### Testing and Debugging
- Create mock subscribers for testing
- Test event propagation and stopping
- Monitor listener execution times
- Implement comprehensive logging

## Next Steps

Now that you know how to subscribe to events, learn about:

- [Creating Custom Backends](./06-creating-custom-backends.md) - How to implement custom backend implementations
- [Framework Integration](./07-framework-integration.md) - How to integrate with Flask, FastAPI, and other frameworks
- [Best Practices](./08-best-practices.md) - Advanced patterns and recommendations

