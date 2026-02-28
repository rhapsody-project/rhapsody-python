# Flask Integration Examples

This document provides practical examples of integrating Rhapsody Signal with Flask applications.

## Basic Flask Integration

```python
from flask import Flask, request, jsonify
from rhapsody_signal import EventDispatcher, Event

app = Flask(__name__)
dispatcher = EventDispatcher()

# Events
class UserRegistrationEvent(Event):
    def __init__(self, user_data: dict, ip_address: str):
        super().__init__()
        self.user_data = user_data
        self.ip_address = ip_address

# Event listeners
def log_user_registration(event: UserRegistrationEvent):
    print(f"User registration from IP {event.ip_address}: {event.user_data['username']}")

def send_welcome_email(event: UserRegistrationEvent):
    print(f"Welcome email sent to {event.user_data['email']}")

# Register listeners
dispatcher.add_listener(UserRegistrationEvent, log_user_registration)
dispatcher.add_listener(UserRegistrationEvent, send_welcome_email)

@app.route('/users', methods=['POST'])
def create_user():
    user_data = request.get_json()
    
    if not user_data or 'username' not in user_data or 'email' not in user_data:
        return jsonify({'error': 'Invalid user data'}), 400
    
    # Create user logic here
    user_id = "user_123"
    
    # Dispatch event
    event = UserRegistrationEvent(user_data, request.remote_addr)
    dispatcher.dispatch(event)
    
    return jsonify({'user_id': user_id, 'message': 'User created successfully'}), 201

if __name__ == '__main__':
    app.run(debug=True)
```

## Flask with Event Subscribers

```python
from flask import Flask, request, jsonify
from rhapsody_signal import EventDispatcher, Event, EventSubscriberInterface

app = Flask(__name__)
dispatcher = EventDispatcher()

# Events
class UserCreatedEvent(Event):
    def __init__(self, user_id: str, username: str, email: str):
        super().__init__()
        self.user_id = user_id
        self.username = username
        self.email = email

# Event subscribers
class UserNotificationSubscriber(EventSubscriberInterface):
    def get_subscribed_events(self) -> dict:
        return {
            UserCreatedEvent: [self.on_user_created]
        }
    
    def on_user_created(self, event: UserCreatedEvent):
        print(f"Welcome notification sent to {event.username} at {event.email}")

# Register subscribers
dispatcher.add_subscriber(UserNotificationSubscriber())

@app.route('/users', methods=['POST'])
def create_user():
    user_data = request.get_json()
    
    if not user_data or 'username' not in user_data or 'email' not in user_data:
        return jsonify({'error': 'Invalid user data'}), 400
    
    # Create user
    user_id = "user_123"
    
    # Dispatch event
    event = UserCreatedEvent(user_id, user_data['username'], user_data['email'])
    dispatcher.dispatch(event)
    
    return jsonify({'user_id': user_id, 'message': 'User created successfully'}), 201

if __name__ == '__main__':
    app.run(debug=True)
```

## Flask with Application Factory

```python
from flask import Flask, request, jsonify
from rhapsody_signal import EventDispatcher, Event, EventSubscriberInterface

def create_app():
    app = Flask(__name__)
    
    # Create event dispatcher
    dispatcher = EventDispatcher()
    
    # Register event subscribers
    register_event_subscribers(dispatcher)
    
    # Register routes
    register_routes(app, dispatcher)
    
    return app

def register_event_subscribers(dispatcher: EventDispatcher):
    dispatcher.add_subscriber(UserNotificationSubscriber())

def register_routes(app: Flask, dispatcher: EventDispatcher):
    @app.route('/users', methods=['POST'])
    def create_user():
        user_data = request.get_json()
        
        if not user_data or 'username' not in user_data:
            return jsonify({'error': 'Invalid user data'}), 400
        
        # Create user
        user_id = "user_123"
        
        # Dispatch event
        event = UserCreatedEvent(user_id, user_data['username'], user_data.get('email'))
        dispatcher.dispatch(event)
        
        return jsonify({'user_id': user_id, 'message': 'User created successfully'}), 201

# Create app instance
app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
```

## Testing Flask Integration

```python
import pytest
from flask import Flask
from rhapsody_signal import EventDispatcher, Event
from unittest.mock import Mock

def create_test_app():
    app = Flask(__name__)
    
    # Create test dispatcher
    dispatcher = EventDispatcher()
    
    @app.route('/test', methods=['POST'])
    def test_endpoint():
        data = request.get_json()
        
        # Dispatch test event
        event = TestEvent(data.get('test_data', 'default'))
        dispatcher.dispatch(event)
        
        return {'message': 'Event dispatched'}
    
    return app, dispatcher

def test_flask_event_dispatching():
    app, dispatcher = create_test_app()
    
    # Create mock listener
    mock_listener = Mock()
    dispatcher.add_listener(TestEvent, mock_listener)
    
    # Test client
    with app.test_client() as client:
        response = client.post('/test', json={'test_data': 'test_value'})
        
        assert response.status_code == 200
        assert response.json['message'] == 'Event dispatched'
        
        # Verify event was dispatched
        mock_listener.assert_called_once()
```

## Complete Flask Application

```python
from flask import Flask, request, jsonify
from rhapsody_signal import EventDispatcher, Event, EventSubscriberInterface
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
dispatcher = EventDispatcher()

# Events
class UserCreatedEvent(Event):
    def __init__(self, user_id: str, username: str, email: str):
        super().__init__()
        self.user_id = user_id
        self.username = username
        self.email = email

class UserUpdatedEvent(Event):
    def __init__(self, user_id: str, updated_fields: dict):
        super().__init__()
        self.user_id = user_id
        self.updated_fields = updated_fields

# Event subscribers
class UserNotificationSubscriber(EventSubscriberInterface):
    def get_subscribed_events(self) -> dict:
        return {
            UserCreatedEvent: [self.on_user_created],
            UserUpdatedEvent: [self.on_user_updated]
        }
    
    def on_user_created(self, event: UserCreatedEvent):
        logger.info(f"Welcome notification sent to {event.username} at {event.email}")
    
    def on_user_updated(self, event: UserUpdatedEvent):
        if 'email' in event.updated_fields:
            logger.info(f"Profile update notification sent to {event.updated_fields['email']}")

class UserAuditSubscriber(EventSubscriberInterface):
    def get_subscribed_events(self) -> dict:
        return {
            UserCreatedEvent: [self.on_user_created],
            UserUpdatedEvent: [self.on_user_updated]
        }
    
    def on_user_created(self, event: UserCreatedEvent):
        logger.info(f"AUDIT: User {event.username} created at {datetime.now()}")
    
    def on_user_updated(self, event: UserUpdatedEvent):
        logger.info(f"AUDIT: User {event.user_id} updated at {datetime.now()}")

# Register subscribers
dispatcher.add_subscriber(UserNotificationSubscriber())
dispatcher.add_subscriber(UserAuditSubscriber())

# Flask routes
@app.route('/users', methods=['POST'])
def create_user():
    user_data = request.get_json()
    
    if not user_data or 'username' not in user_data or 'email' not in user_data:
        return jsonify({'error': 'Invalid user data'}), 400
    
    # Create user
    user_id = "user_123"
    
    # Dispatch event
    event = UserCreatedEvent(user_id, user_data['username'], user_data['email'])
    dispatcher.dispatch(event)
    
    return jsonify({'user_id': user_id, 'message': 'User created successfully'}), 201

@app.route('/users/<user_id>', methods=['PUT'])
def update_user(user_id):
    update_data = request.get_json()
    
    if not update_data:
        return jsonify({'error': 'No update data provided'}), 400
    
    # Update user logic here
    
    # Dispatch event
    event = UserUpdatedEvent(user_id, update_data)
    dispatcher.dispatch(event)
    
    return jsonify({'message': 'User updated successfully'})

if __name__ == '__main__':
    app.run(debug=True)
```

## Best Practices for Flask Integration

1. **Use Application Factory Pattern**: Create dispatchers in application factory
2. **Register Subscribers Early**: Register all subscribers when app starts
3. **Handle Errors Gracefully**: Always handle exceptions in event listeners
4. **Use Background Tasks**: Consider using Celery for heavy event processing
5. **Test Event Dispatching**: Mock dispatchers in tests

## Next Steps

- Explore [FastAPI Integration Examples](./fastapi-integration.md)
- Review [Standard Python Examples](./standard-python.md)
- Learn about [Framework Integration](./../07-framework-integration.md)

