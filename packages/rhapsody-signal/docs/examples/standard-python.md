# Standard Python Examples

This document provides comprehensive examples of using Rhapsody Signal in standard Python applications. These examples demonstrate common patterns and use cases without any specific framework dependencies.

## Basic Event Dispatching

### Simple Event Creation and Dispatching

```python
from rhapsody_signal import EventDispatcher, Event

# Create an event dispatcher
dispatcher = EventDispatcher()

# Define a simple event
class UserCreatedEvent(Event):
    def __init__(self, user_id: str, username: str):
        super().__init__()
        self.user_id = user_id
        self.username = username

# Define event listeners
def log_user_creation(event: UserCreatedEvent):
    print(f"User created: {event.username} with ID {event.user_id}")

def send_welcome_email(event: UserCreatedEvent):
    print(f"Welcome email sent to {event.username}")

def update_user_count(event: UserCreatedEvent):
    print(f"User count updated for {event.username}")

# Register listeners
dispatcher.add_listener(UserCreatedEvent, log_user_creation)
dispatcher.add_listener(UserCreatedEvent, send_welcome_email)
dispatcher.add_listener(UserCreatedEvent, update_user_count)

# Create and dispatch an event
event = UserCreatedEvent("123", "john_doe")
dispatcher.dispatch(event)

# Output:
# User created: john_doe with ID 123
# Welcome email sent to john_doe
# User count updated for john_doe
```

### Event with Data Storage

```python
from rhapsody_signal import Event, EventDispatcher
from datetime import datetime

class OrderEvent(Event):
    def __init__(self, order_id: str, customer_id: str, amount: float):
        super().__init__()
        self.order_id = order_id
        self.customer_id = customer_id
        self.amount = amount
        
        # Store additional data using the built-in data storage
        self.set_data('timestamp', datetime.now().isoformat())
        self.set_data('currency', 'USD')

# Event listeners
def process_order(event: OrderEvent):
    print(f"Processing order {event.order_id} for customer {event.customer_id}")
    print(f"Amount: ${event.amount} {event.get_data('currency')}")
    print(f"Timestamp: {event.get_data('timestamp')}")

def calculate_tax(event: OrderEvent):
    tax_rate = 0.08  # 8% tax
    tax_amount = event.amount * tax_rate
    event.set_data('tax_amount', tax_amount)
    print(f"Tax calculated: ${tax_amount}")

def send_confirmation(event: OrderEvent):
    total = event.amount + event.get_data('tax_amount', 0)
    print(f"Order confirmation sent. Total: ${total}")

# Setup and usage
dispatcher = EventDispatcher()
dispatcher.add_listener(OrderEvent, process_order)
dispatcher.add_listener(OrderEvent, calculate_tax)
dispatcher.add_listener(OrderEvent, send_confirmation)

# Create and dispatch event
order = OrderEvent("ORD-001", "CUST-123", 99.99)
dispatcher.dispatch(order)
```

## Event Subscribers

### Basic Event Subscriber

```python
from rhapsody_signal import EventDispatcher, Event, EventSubscriberInterface

class UserCreatedEvent(Event):
    def __init__(self, user_id: str, username: str, email: str):
        super().__init__()
        self.user_id = user_id
        self.username = username
        self.email = email

class UserNotificationSubscriber(EventSubscriberInterface):
    def get_subscribed_events(self) -> dict:
        return {
            UserCreatedEvent: [self.on_user_created]
        }
    
    def on_user_created(self, event: UserCreatedEvent):
        print(f"Welcome notification sent to {event.username} at {event.email}")

class UserAuditSubscriber(EventSubscriberInterface):
    def get_subscribed_events(self) -> dict:
        return {
            UserCreatedEvent: [self.on_user_created]
        }
    
    def on_user_created(self, event: UserCreatedEvent):
        print(f"Audit log: User {event.username} created at {datetime.now()}")

# Usage
dispatcher = EventDispatcher()
dispatcher.add_subscriber(UserNotificationSubscriber())
dispatcher.add_subscriber(UserAuditSubscriber())

event = UserCreatedEvent("123", "john_doe", "john@example.com")
dispatcher.dispatch(event)
```

### Multi-Event Subscriber

```python
from rhapsody_signal import EventDispatcher, Event, EventSubscriberInterface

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

class UserLifecycleSubscriber(EventSubscriberInterface):
    def get_subscribed_events(self) -> dict:
        return {
            UserCreatedEvent: [self.on_user_created],
            UserUpdatedEvent: [self.on_user_updated],
            UserDeletedEvent: [self.on_user_deleted]
        }
    
    def on_user_created(self, event: UserCreatedEvent):
        print(f"User {event.username} created - setting up account")
        self._setup_user_account(event.user_id)
    
    def on_user_updated(self, event: UserUpdatedEvent):
        print(f"User {event.user_id} updated - fields: {event.updated_fields}")
        self._sync_user_data(event.user_id, event.updated_fields)
    
    def on_user_deleted(self, event: UserDeletedEvent):
        print(f"User {event.user_id} deleted by {event.deleted_by}")
        self._cleanup_user_data(event.user_id)
    
    def _setup_user_account(self, user_id: str):
        print(f"Setting up account for user {user_id}")
    
    def _sync_user_data(self, user_id: str, fields: dict):
        print(f"Syncing data for user {user_id}")
    
    def _cleanup_user_data(self, user_id: str):
        print(f"Cleaning up data for user {user_id}")

# Usage
dispatcher = EventDispatcher()
dispatcher.add_subscriber(UserLifecycleSubscriber())

# Test different events
events = [
    UserCreatedEvent("123", "john_doe"),
    UserUpdatedEvent("123", {"email": "john.doe@example.com"}),
    UserDeletedEvent("123", "admin_user")
]

for event in events:
    print(f"\n--- Dispatching {event.__class__.__name__} ---")
    dispatcher.dispatch(event)
```

## Priority-Based Event Handling

### Listener Priority Management

```python
from rhapsody_signal import EventDispatcher, Event

class PaymentEvent(Event):
    def __init__(self, payment_id: str, amount: float, status: str):
        super().__init__()
        self.payment_id = payment_id
        self.amount = amount
        self.status = status

# High priority listeners (execute first)
def validate_payment(event: PaymentEvent):
    print(f"[HIGH] Validating payment {event.payment_id}")
    if event.status != 'pending':
        event.stop_propagation()
        print("Payment validation failed - stopping propagation")

def security_check(event: PaymentEvent):
    if not event.is_propagation_stopped():
        print(f"[HIGH] Security check passed for payment {event.payment_id}")

# Medium priority listeners
def process_payment(event: PaymentEvent):
    if not event.is_propagation_stopped():
        print(f"[MEDIUM] Processing payment {event.payment_id}")

def update_inventory(event: PaymentEvent):
    if not event.is_propagation_stopped():
        print(f"[MEDIUM] Updating inventory for payment {event.payment_id}")

# Low priority listeners (execute last)
def log_payment(event: PaymentEvent):
    if not event.is_propagation_stopped():
        print(f"[LOW] Payment {event.payment_id} logged")

def send_notification(event: PaymentEvent):
    if not event.is_propagation_stopped():
        print(f"[LOW] Notification sent for payment {event.payment_id}")

# Register listeners with priorities
dispatcher = EventDispatcher()
dispatcher.add_listener(PaymentEvent, validate_payment, priority=100)  # Highest
dispatcher.add_listener(PaymentEvent, security_check, priority=90)
dispatcher.add_listener(PaymentEvent, process_payment, priority=50)
dispatcher.add_listener(PaymentEvent, update_inventory, priority=40)
dispatcher.add_listener(PaymentEvent, log_payment, priority=10)
dispatcher.add_listener(PaymentEvent, send_notification, priority=5)   # Lowest

# Test with valid payment
print("=== Valid Payment ===")
valid_payment = PaymentEvent("PAY-001", 99.99, "pending")
dispatcher.dispatch(valid_payment)

print("\n=== Invalid Payment ===")
invalid_payment = PaymentEvent("PAY-002", 99.99, "failed")
dispatcher.dispatch(invalid_payment)
```

## Event Propagation Control

### Stopping Event Propagation

```python
from rhapsody_signal import EventDispatcher, Event

class SecurityEvent(Event):
    def __init__(self, user_id: str, action: str, ip_address: str):
        super().__init__()
        self.user_id = user_id
        self.action = action
        self.ip_address = ip_address

def security_validator(event: SecurityEvent):
    """First listener - validates security"""
    print(f"Security validation for {event.action} from {event.ip_address}")
    
    # Block certain IP addresses
    blocked_ips = ["192.168.1.100", "10.0.0.50"]
    if event.ip_address in blocked_ips:
        print(f"Blocked IP {event.ip_address} - stopping propagation")
        event.stop_propagation()
        return
    
    print("Security validation passed")

def action_logger(event: SecurityEvent):
    """Second listener - logs actions"""
    if event.is_propagation_stopped():
        print("Action logging skipped - propagation stopped")
        return
    
    print(f"Action logged: {event.action} by user {event.user_id}")

def admin_notifier(event: SecurityEvent):
    """Third listener - notifies admin"""
    if event.is_propagation_stopped():
        print("Admin notification skipped - propagation stopped")
        return
    
    print(f"Admin notified of {event.action} by user {event.user_id}")

# Setup
dispatcher = EventDispatcher()
dispatcher.add_listener(SecurityEvent, security_validator, priority=100)
dispatcher.add_listener(SecurityEvent, action_logger, priority=50)
dispatcher.add_listener(SecurityEvent, admin_notifier, priority=10)

# Test with allowed IP
print("=== Allowed IP ===")
allowed_event = SecurityEvent("user123", "login", "192.168.1.101")
dispatcher.dispatch(allowed_event)

print("\n=== Blocked IP ===")
blocked_event = SecurityEvent("user456", "login", "192.168.1.100")
dispatcher.dispatch(blocked_event)
```

## Conditional Event Handling

### Conditional Listener Execution

```python
from rhapsody_signal import EventDispatcher, Event

class UserActionEvent(Event):
    def __init__(self, user_id: str, action: str, user_type: str, amount: float = 0):
        super().__init__()
        self.user_id = user_id
        self.action = action
        self.user_type = user_type
        self.amount = amount

def premium_feature_handler(event: UserActionEvent):
    """Handle premium user features"""
    if event.user_type == 'premium':
        print(f"Premium feature '{event.action}' activated for user {event.user_id}")
    else:
        print(f"Premium feature '{event.action}' not available for {event.user_type} users")

def high_value_handler(event: UserActionEvent):
    """Handle high-value transactions"""
    if event.amount >= 1000:
        print(f"High-value transaction: ${event.amount} by user {event.user_id}")
        # Additional processing for high-value transactions
    else:
        print(f"Standard transaction: ${event.amount} by user {event.user_id}")

def admin_action_handler(event: UserActionEvent):
    """Handle admin actions"""
    if event.action in ['delete_user', 'modify_permissions', 'system_config']:
        print(f"Admin action '{event.action}' performed by user {event.user_id}")
        # Additional security checks for admin actions
    else:
        print(f"Regular action '{event.action}' by user {event.user_id}")

# Setup
dispatcher = EventDispatcher()
dispatcher.add_listener(UserActionEvent, premium_feature_handler)
dispatcher.add_listener(UserActionEvent, high_value_handler)
dispatcher.add_listener(UserActionEvent, admin_action_handler)

# Test different scenarios
test_events = [
    UserActionEvent("user1", "advanced_analytics", "premium"),
    UserActionEvent("user2", "basic_report", "standard"),
    UserActionEvent("user3", "purchase", "premium", 1500.00),
    UserActionEvent("user4", "purchase", "standard", 99.99),
    UserActionEvent("admin1", "delete_user", "admin"),
    UserActionEvent("user5", "view_profile", "standard")
]

for event in test_events:
    print(f"\n--- Testing {event.action} for {event.user_type} user ---")
    dispatcher.dispatch(event)
```

## Error Handling in Event Listeners

### Safe Event Processing

```python
from rhapsody_signal import EventDispatcher, Event
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataProcessingEvent(Event):
    def __init__(self, data_id: str, data_size: int, priority: str = "normal"):
        super().__init__()
        self.data_id = data_id
        self.data_size = data_size
        self.priority = priority

def safe_data_processor(event: DataProcessingEvent):
    """Process data with comprehensive error handling"""
    try:
        print(f"Processing data {event.data_id} (size: {event.data_size})")
        
        # Simulate data processing
        if event.data_size > 1000:
            raise ValueError("Data too large for processing")
        
        print(f"Data {event.data_id} processed successfully")
        
    except ValueError as e:
        logger.error(f"Validation error processing data {event.data_id}: {e}")
        # Don't re-raise - let other listeners continue
    except Exception as e:
        logger.error(f"Unexpected error processing data {event.data_id}: {e}")
        # Don't re-raise - let other listeners continue

def data_logger(event: DataProcessingEvent):
    """Log data processing events"""
    try:
        logger.info(f"Data processing event: {event.data_id}, size: {event.data_size}, priority: {event.priority}")
    except Exception as e:
        logger.error(f"Error in data logger: {e}")

def data_metrics(event: DataProcessingEvent):
    """Update processing metrics"""
    try:
        # Simulate metrics update
        if event.priority == "high":
            print(f"High priority data {event.data_id} - updating urgent metrics")
        else:
            print(f"Standard data {event.data_id} - updating regular metrics")
            
    except Exception as e:
        logger.error(f"Error updating metrics for data {event.data_id}: {e}")

def critical_data_handler(event: DataProcessingEvent):
    """Handle critical data processing"""
    try:
        if event.priority == "critical":
            print(f"CRITICAL: Processing critical data {event.data_id}")
            # Additional critical processing logic
        else:
            print(f"Non-critical data {event.data_id} - standard processing")
            
    except Exception as e:
        logger.error(f"Critical error in critical data handler: {e}")
        # For critical errors, we might want to re-raise
        raise

# Setup
dispatcher = EventDispatcher()
dispatcher.add_listener(DataProcessingEvent, safe_data_processor)
dispatcher.add_listener(DataProcessingEvent, data_logger)
dispatcher.add_listener(DataProcessingEvent, data_metrics)
dispatcher.add_listener(DataProcessingEvent, critical_data_handler)

# Test different data scenarios
test_data = [
    DataProcessingEvent("data_001", 500, "normal"),
    DataProcessingEvent("data_002", 1500, "high"),      # Will cause error
    DataProcessingEvent("data_003", 200, "critical"),
    DataProcessingEvent("data_004", 800, "normal")
]

for data_event in test_data:
    print(f"\n--- Processing {data_event.data_id} ---")
    try:
        dispatcher.dispatch(data_event)
    except Exception as e:
        logger.error(f"Failed to process {data_event.data_id}: {e}")
```

## Complete Application Example

### User Management System

```python
from rhapsody_signal import EventDispatcher, Event, EventSubscriberInterface
from datetime import datetime
import uuid
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Event classes
class UserCreatedEvent(Event):
    def __init__(self, user_id: str, username: str, email: str, user_type: str = "standard"):
        super().__init__()
        self.user_id = user_id
        self.username = username
        self.email = email
        self.user_type = user_type
        self.set_data('created_at', datetime.now().isoformat())

class UserUpdatedEvent(Event):
    def __init__(self, user_id: str, updated_fields: dict, updated_by: str):
        super().__init__()
        self.user_id = user_id
        self.updated_fields = updated_fields
        self.updated_by = updated_by
        self.set_data('updated_at', datetime.now().isoformat())

class UserDeletedEvent(Event):
    def __init__(self, user_id: str, deleted_by: str, reason: str = ""):
        super().__init__()
        self.user_id = user_id
        self.deleted_by = deleted_by
        self.reason = reason
        self.set_data('deleted_at', datetime.now().isoformat())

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
    def log_action(self, user_id: str, action: str, details: dict) -> None:
        logger.info(f"AUDIT: User {user_id} - {action} - {details}")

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
        """Handle user creation notifications"""
        try:
            # Send welcome email
            welcome_subject = "Welcome to our platform!"
            welcome_body = f"Hello {event.username}, welcome to our platform!"
            self.email_service.send_email(event.email, welcome_subject, welcome_body)
            
            # Send push notification
            welcome_message = "Welcome! Your account has been created successfully."
            self.notification_service.send_push_notification(event.user_id, welcome_message)
            
            logger.info(f"Welcome notifications sent for user {event.username}")
            
        except Exception as e:
            logger.error(f"Error sending welcome notifications for user {event.username}: {e}")
    
    def on_user_updated(self, event: UserUpdatedEvent):
        """Handle user update notifications"""
        try:
            if 'email' in event.updated_fields:
                update_subject = "Profile Updated"
                update_body = "Your profile has been updated successfully."
                self.email_service.send_email(event.updated_fields['email'], update_subject, update_body)
            
            logger.info(f"Update notifications sent for user {event.user_id}")
            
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
            {
                'username': event.username,
                'email': event.email,
                'user_type': event.user_type,
                'created_at': event.get_data('created_at')
            }
        )
    
    def on_user_updated(self, event: UserUpdatedEvent):
        """Audit user updates"""
        self.audit_service.log_action(
            event.user_id,
            'user_updated',
            {
                'updated_fields': event.updated_fields,
                'updated_by': event.updated_by,
                'updated_at': event.get_data('updated_at')
            }
        )
    
    def on_user_deleted(self, event: UserDeletedEvent):
        """Audit user deletion"""
        self.audit_service.log_action(
            event.user_id,
            'user_deleted',
            {
                'deleted_by': event.deleted_by,
                'reason': event.reason,
                'deleted_at': event.get_data('deleted_at')
            }
        )

# Individual event listeners
def user_activity_logger(event: Event):
    """Log all user-related activities"""
    event_type = event.__class__.__name__
    user_id = getattr(event, 'user_id', 'unknown')
    logger.info(f"User activity: {event_type} for user {user_id}")

def user_metrics_collector(event: Event):
    """Collect metrics for user actions"""
    event_type = event.__class__.__name__
    user_id = getattr(event, 'user_id', 'unknown')
    logger.info(f"Metrics collected: {event_type} for user {user_id}")

# User management service
class UserService:
    def __init__(self, dispatcher: EventDispatcher):
        self.dispatcher = dispatcher
        self.users = {}  # Simple in-memory storage
    
    def create_user(self, username: str, email: str, user_type: str = "standard") -> str:
        """Create a new user and dispatch events"""
        try:
            user_id = str(uuid.uuid4())
            self.users[user_id] = {
                'username': username,
                'email': email,
                'user_type': user_type,
                'created_at': datetime.now()
            }
            
            # Dispatch user created event
            event = UserCreatedEvent(user_id, username, email, user_type)
            self.dispatcher.dispatch(event)
            
            logger.info(f"User {username} created successfully with ID {user_id}")
            return user_id
            
        except Exception as e:
            logger.error(f"Error creating user {username}: {e}")
            raise
    
    def update_user(self, user_id: str, updated_fields: dict, updated_by: str) -> bool:
        """Update user and dispatch event"""
        try:
            if user_id not in self.users:
                raise ValueError(f"User {user_id} not found")
            
            # Update user data
            for field, value in updated_fields.items():
                if field in self.users[user_id]:
                    self.users[user_id][field] = value
            
            # Dispatch user updated event
            event = UserUpdatedEvent(user_id, updated_fields, updated_by)
            self.dispatcher.dispatch(event)
            
            logger.info(f"User {user_id} updated successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error updating user {user_id}: {e}")
            return False
    
    def delete_user(self, user_id: str, deleted_by: str, reason: str = "") -> bool:
        """Delete user and dispatch event"""
        try:
            if user_id not in self.users:
                raise ValueError(f"User {user_id} not found")
            
            username = self.users[user_id]['username']
            del self.users[user_id]
            
            # Dispatch user deleted event
            event = UserDeletedEvent(user_id, deleted_by, reason)
            self.dispatcher.dispatch(event)
            
            logger.info(f"User {username} (ID: {user_id}) deleted successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting user {user_id}: {e}")
            return False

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
    
    # Create user service
    user_service = UserService(dispatcher)
    
    # Demonstrate user lifecycle
    logger.info("=== Starting User Management Demo ===")
    
    # Create users
    user1_id = user_service.create_user("john_doe", "john@example.com", "premium")
    user2_id = user_service.create_user("jane_smith", "jane@example.com", "standard")
    
    # Update user
    user_service.update_user(user1_id, {"email": "john.doe@example.com"}, "system")
    
    # Delete user
    user_service.delete_user(user2_id, "admin_user", "Account closure requested")
    
    logger.info("=== User Management Demo Completed ===")
    
    # Display final user state
    logger.info(f"Remaining users: {len(user_service.users)}")
    for user_id, user_data in user_service.users.items():
        logger.info(f"User: {user_data['username']} ({user_id}) - {user_data['user_type']}")

if __name__ == "__main__":
    main()
```

## Best Practices Demonstrated

### 1. Event Design
- Events are focused and single-purpose
- Events include all necessary data for listeners
- Events use descriptive names ending with "Event"
- Events implement proper data storage and access methods

### 2. Listener Implementation
- All listeners handle exceptions gracefully
- Listeners check propagation status before processing
- Listeners use appropriate logging levels
- Listeners are idempotent when possible

### 3. Subscriber Organization
- Subscribers are organized by responsibility
- Subscribers use dependency injection for services
- Subscribers handle multiple related event types
- Subscribers implement proper error handling

### 4. Service Integration
- Services are decoupled from event dispatching
- Services focus on their core responsibilities
- Services are easily testable and mockable
- Services use proper logging and error handling

### 5. Event Flow Control
- Events use propagation control when appropriate
- Listeners respect propagation stopping
- Priority-based execution for critical operations
- Conditional processing based on event data

This comprehensive example demonstrates how to build a robust, event-driven application using Rhapsody Signal with proper separation of concerns, error handling, and maintainable code structure.

