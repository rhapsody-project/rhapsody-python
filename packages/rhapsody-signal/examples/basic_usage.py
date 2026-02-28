#!/usr/bin/env python3
"""
Basic usage example for Rhapsody Signal.

This example demonstrates the core functionality of the event dispatcher
framework, including creating events, adding listeners, and dispatching events.
"""

from rhapsody_signal import (
    EventDispatcher, 
    Event, 
    EventSubscriberInterface,
    GenericEvent
)


class UserCreatedEvent(Event):
    """Event that is dispatched when a user is created."""
    
    def __init__(self, user_id: str, username: str, email: str):
        super().__init__()
        self.user_id = user_id
        self.username = username
        self.email = email


class UserDeletedEvent(Event):
    """Event that is dispatched when a user is deleted."""
    
    def __init__(self, user_id: str, username: str):
        super().__init__()
        self.user_id = user_id
        self.username = username


class UserNotificationSubscriber(EventSubscriberInterface):
    """Subscriber that handles user-related notifications."""
    
    def get_subscribed_events(self):
        return {
            UserCreatedEvent: [self.send_welcome_email, self.log_user_creation],
            UserDeletedEvent: [self.log_user_deletion]
        }
    
    def send_welcome_email(self, event: UserCreatedEvent):
        print(f"📧 Sending welcome email to {event.email}")
    
    def log_user_creation(self, event: UserCreatedEvent):
        print(f"📝 Logging user creation: {event.username} (ID: {event.user_id})")
    
    def log_user_deletion(self, event: UserDeletedEvent):
        print(f"🗑️  Logging user deletion: {event.username} (ID: {event.user_id})")


class UserAuditSubscriber(EventSubscriberInterface):
    """Subscriber that handles user audit logging."""
    
    def get_subscribed_events(self):
        return {
            UserCreatedEvent: [self.audit_user_creation],
            UserDeletedEvent: [self.audit_user_deletion]
        }
    
    def audit_user_creation(self, event: UserCreatedEvent):
        print(f"🔍 AUDIT: User {event.username} created at {self._get_timestamp()}")
    
    def audit_user_deletion(self, event: UserDeletedEvent):
        print(f"🔍 AUDIT: User {event.username} deleted at {self._get_timestamp()}")
    
    def _get_timestamp(self):
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def main():
    """Main function demonstrating the event dispatcher."""
    print("🚀 Rhapsody Signal - Basic Usage Example")
    print("=" * 50)
    
    # Create the event dispatcher
    dispatcher = EventDispatcher()
    
    # Add subscribers
    notification_subscriber = UserNotificationSubscriber()
    audit_subscriber = UserAuditSubscriber()
    
    dispatcher.add_subscriber(notification_subscriber)
    dispatcher.add_subscriber(audit_subscriber)
    
    # Add a custom listener function
    def custom_user_listener(event):
        print(f"🎯 Custom listener: Processing {type(event).__name__}")
    
    dispatcher.add_listener(UserCreatedEvent, custom_user_listener, priority=100)
    
    print("\n📋 Registered listeners:")
    print(f"  - UserCreatedEvent: {dispatcher.get_listener_count(UserCreatedEvent)} listeners")
    print(f"  - UserDeletedEvent: {dispatcher.get_listener_count(UserDeletedEvent)} listeners")
    
    # Create and dispatch events
    print("\n👤 Creating user...")
    user_created_event = UserCreatedEvent("123", "john_doe", "john@example.com")
    dispatcher.dispatch(user_created_event)
    
    print("\n🗑️  Deleting user...")
    user_deleted_event = UserDeletedEvent("123", "john_doe")
    dispatcher.dispatch(user_deleted_event)
    
    # Demonstrate GenericEvent usage
    print("\n🔧 Using GenericEvent...")
    generic_event = GenericEvent(
        subject="order", 
        arguments={"order_id": "456", "amount": 99.99, "status": "pending"}
    )
    
    def handle_order_event(event):
        print(f"📦 Processing order: {event.subject}")
        print(f"   Order ID: {event.get_argument('order_id')}")
        print(f"   Amount: ${event.get_argument('amount')}")
        print(f"   Status: {event.get_argument('status')}")
    
    dispatcher.add_listener(GenericEvent, handle_order_event)
    dispatcher.dispatch(generic_event)
    
    # Demonstrate event propagation control
    print("\n⏹️  Demonstrating event propagation control...")
    
    def first_listener(event):
        print("   1️⃣  First listener called")
        event.stop_propagation()
    
    def second_listener(event):
        print("   2️⃣  Second listener called (should not see this)")
    
    dispatcher.add_listener(GenericEvent, first_listener, priority=10)
    dispatcher.add_listener(GenericEvent, second_listener, priority=0)
    
    test_event = GenericEvent("test")
    dispatcher.dispatch(test_event)
    
    print("\n✅ Example completed successfully!")


if __name__ == "__main__":
    main()
