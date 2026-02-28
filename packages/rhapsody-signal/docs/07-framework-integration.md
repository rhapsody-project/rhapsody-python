# Framework Integration

This guide covers how to integrate Rhapsody Signal with popular Python web frameworks like Flask and FastAPI. You'll learn practical patterns for integrating event dispatching into your web applications.

## Flask Integration

### Basic Flask Integration

```python
from flask import Flask, request, jsonify
from rhapsody_signal import EventDispatcher, Event

app = Flask(__name__)

# Create event dispatcher
dispatcher = EventDispatcher()

# Define events
class UserRegistrationEvent(Event):
    def __init__(self, user_data: dict, ip_address: str):
        super().__init__()
        self.user_data = user_data
        self.ip_address = ip_address

class UserLoginEvent(Event):
    def __init__(self, user_id: str, ip_address: str, success: bool):
        super().__init__()
        self.user_id = user_id
        self.ip_address = ip_address
        self.success = success

# Event listeners
def log_user_registration(event: UserRegistrationEvent):
    print(f"User registration from IP {event.ip_address}: {event.user_data['username']}")

def send_welcome_email(event: UserRegistrationEvent):
    print(f"Welcome email sent to {event.user_data['email']}")

def log_user_login(event: UserLoginEvent):
    status = "successful" if event.success else "failed"
    print(f"User login {status} from IP {event.ip_address}")

# Register listeners
dispatcher.add_listener(UserRegistrationEvent, log_user_registration)
dispatcher.add_listener(UserRegistrationEvent, send_welcome_email)
dispatcher.add_listener(UserLoginEvent, log_user_login)

@app.route('/users', methods=['POST'])
def create_user():
    """Create a new user"""
    user_data = request.get_json()
    
    # Validate user data
    if not user_data or 'username' not in user_data or 'email' not in user_data:
        return jsonify({'error': 'Invalid user data'}), 400
    
    # Create user logic here
    user_id = "user_123"  # In real app, save to database
    
    # Dispatch user registration event
    event = UserRegistrationEvent(user_data, request.remote_addr)
    dispatcher.dispatch(event)
    
    return jsonify({'user_id': user_id, 'message': 'User created successfully'}), 201

@app.route('/login', methods=['POST'])
def login():
    """User login"""
    login_data = request.get_json()
    
    if not login_data or 'username' not in login_data or 'password' not in login_data:
        return jsonify({'error': 'Invalid login data'}), 400
    
    # Login logic here
    success = True  # In real app, validate credentials
    user_id = "user_123"
    
    # Dispatch login event
    event = UserLoginEvent(user_id, request.remote_addr, success)
    dispatcher.dispatch(event)
    
    if success:
        return jsonify({'message': 'Login successful', 'user_id': user_id})
    else:
        return jsonify({'error': 'Invalid credentials'}), 401

if __name__ == '__main__':
    app.run(debug=True)
```

### Flask with Event Subscribers

```python
from flask import Flask, request, jsonify
from rhapsody_signal import EventDispatcher, Event, EventSubscriberInterface
from datetime import datetime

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
        print(f"Welcome notification sent to {event.username} at {event.email}")
    
    def on_user_updated(self, event: UserUpdatedEvent):
        if 'email' in event.updated_fields:
            print(f"Profile update notification sent to {event.updated_fields['email']}")

class UserAuditSubscriber(EventSubscriberInterface):
    def get_subscribed_events(self) -> dict:
        return {
            UserCreatedEvent: [self.on_user_created],
            UserUpdatedEvent: [self.on_user_updated]
        }
    
    def on_user_created(self, event: UserCreatedEvent):
        print(f"AUDIT: User {event.username} created at {datetime.now()}")
    
    def on_user_updated(self, event: UserUpdatedEvent):
        print(f"AUDIT: User {event.user_id} updated at {datetime.now()}")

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

### Flask with Application Factory Pattern

```python
from flask import Flask, request, jsonify
from rhapsody_signal import EventDispatcher, Event, EventSubscriberInterface

def create_app():
    """Application factory for Flask"""
    app = Flask(__name__)
    
    # Create event dispatcher
    dispatcher = EventDispatcher()
    
    # Register event subscribers
    register_event_subscribers(dispatcher)
    
    # Register routes
    register_routes(app, dispatcher)
    
    return app

def register_event_subscribers(dispatcher: EventDispatcher):
    """Register all event subscribers"""
    from .subscribers import UserNotificationSubscriber, UserAuditSubscriber
    
    dispatcher.add_subscriber(UserNotificationSubscriber())
    dispatcher.add_subscriber(UserAuditSubscriber())

def register_routes(app: Flask, dispatcher: EventDispatcher):
    """Register Flask routes with event dispatcher"""
    
    @app.route('/users', methods=['POST'])
    def create_user():
        user_data = request.get_json()
        
        if not user_data or 'username' not in user_data:
            return jsonify({'error': 'Invalid user data'}), 400
        
        # Create user
        user_id = "user_123"
        
        # Dispatch event
        from .events import UserCreatedEvent
        event = UserCreatedEvent(user_id, user_data['username'], user_data.get('email'))
        dispatcher.dispatch(event)
        
        return jsonify({'user_id': user_id, 'message': 'User created successfully'}), 201

# Create app instance
app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
```

## FastAPI Integration

### Basic FastAPI Integration

```python
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from rhapsody_signal import EventDispatcher, Event
from typing import Optional

app = FastAPI(title="Event-Driven API")

# Create event dispatcher
dispatcher = EventDispatcher()

# Pydantic models
class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserUpdate(BaseModel):
    email: Optional[str] = None
    full_name: Optional[str] = None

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

# Event listeners
def log_user_creation(event: UserCreatedEvent):
    print(f"User created: {event.username} with ID {event.user_id}")

def send_welcome_email(event: UserCreatedEvent):
    print(f"Welcome email sent to {event.email}")

def log_user_update(event: UserUpdatedEvent):
    print(f"User {event.user_id} updated: {event.updated_fields}")

# Register listeners
dispatcher.add_listener(UserCreatedEvent, log_user_creation)
dispatcher.add_listener(UserCreatedEvent, send_welcome_email)
dispatcher.add_listener(UserUpdatedEvent, log_user_update)

@app.post("/users", status_code=201)
async def create_user(user: UserCreate, request: Request):
    """Create a new user"""
    # Create user logic here
    user_id = "user_123"
    
    # Dispatch event
    event = UserCreatedEvent(user_id, user.username, user.email)
    dispatcher.dispatch(event)
    
    return {"user_id": user_id, "message": "User created successfully"}

@app.put("/users/{user_id}")
async def update_user(user_id: str, user_update: UserUpdate):
    """Update user information"""
    # Update user logic here
    
    # Prepare updated fields
    updated_fields = {}
    if user_update.email is not None:
        updated_fields['email'] = user_update.email
    if user_update.full_name is not None:
        updated_fields['full_name'] = user_update.full_name
    
    if not updated_fields:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    # Dispatch event
    event = UserUpdatedEvent(user_id, updated_fields)
    dispatcher.dispatch(event)
    
    return {"message": "User updated successfully"}

@app.get("/users/{user_id}")
async def get_user(user_id: str):
    """Get user information"""
    # Get user logic here
    return {"user_id": user_id, "username": "john_doe", "email": "john@example.com"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### FastAPI with Dependency Injection

```python
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from rhapsody_signal import EventDispatcher, Event, EventSubscriberInterface
from typing import Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Event-Driven API with DI")

# Pydantic models
class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserUpdate(BaseModel):
    email: Optional[str] = None
    full_name: Optional[str] = None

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
        logger.info(f"AUDIT: User {event.username} created")
    
    def on_user_updated(self, event: UserUpdatedEvent):
        logger.info(f"AUDIT: User {event.user_id} updated")

# Dependency injection
def get_event_dispatcher() -> EventDispatcher:
    """Dependency to get event dispatcher"""
    dispatcher = EventDispatcher()
    
    # Register subscribers
    dispatcher.add_subscriber(UserNotificationSubscriber())
    dispatcher.add_subscriber(UserAuditSubscriber())
    
    return dispatcher

# FastAPI routes
@app.post("/users", status_code=201)
async def create_user(
    user: UserCreate, 
    dispatcher: EventDispatcher = Depends(get_event_dispatcher)
):
    """Create a new user"""
    # Create user logic here
    user_id = "user_123"
    
    # Dispatch event
    event = UserCreatedEvent(user_id, user.username, user.email)
    dispatcher.dispatch(event)
    
    return {"user_id": user_id, "message": "User created successfully"}

@app.put("/users/{user_id}")
async def update_user(
    user_id: str, 
    user_update: UserUpdate,
    dispatcher: EventDispatcher = Depends(get_event_dispatcher)
):
    """Update user information"""
    # Update user logic here
    
    # Prepare updated fields
    updated_fields = {}
    if user_update.email is not None:
        updated_fields['email'] = user_update.email
    if user_update.full_name is not None:
        updated_fields['full_name'] = user_update.full_name
    
    if not updated_fields:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    # Dispatch event
    event = UserUpdatedEvent(user_id, updated_fields)
    dispatcher.dispatch(event)
    
    return {"message": "User updated successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### FastAPI with Background Tasks

```python
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from rhapsody_signal import EventDispatcher, Event
from typing import Optional
import asyncio

app = FastAPI(title="Event-Driven API with Background Tasks")

# Create event dispatcher
dispatcher = EventDispatcher()

# Pydantic models
class OrderCreate(BaseModel):
    customer_id: str
    items: list
    total: float

class OrderEvent(Event):
    def __init__(self, order_id: str, customer_id: str, total: float):
        super().__init__()
        self.order_id = order_id
        self.customer_id = customer_id
        self.total = total

# Event listeners
def process_order_inventory(event: OrderEvent):
    """Process inventory updates"""
    print(f"Updating inventory for order {event.order_id}")

def send_order_confirmation(event: OrderEvent):
    """Send order confirmation"""
    print(f"Sending confirmation for order {event.order_id}")

def update_customer_stats(event: OrderEvent):
    """Update customer statistics"""
    print(f"Updating stats for customer {event.customer_id}")

# Register listeners
dispatcher.add_listener(OrderEvent, process_order_inventory)
dispatcher.add_listener(OrderEvent, send_order_confirmation)
dispatcher.add_listener(OrderEvent, update_customer_stats)

async def dispatch_order_event(order_id: str, customer_id: str, total: float):
    """Dispatch order event asynchronously"""
    event = OrderEvent(order_id, customer_id, total)
    dispatcher.dispatch(event)

@app.post("/orders", status_code=201)
async def create_order(
    order: OrderCreate, 
    background_tasks: BackgroundTasks
):
    """Create a new order"""
    # Create order logic here
    order_id = "order_123"
    
    # Add background task to dispatch event
    background_tasks.add_task(
        dispatch_order_event, 
        order_id, 
        order.customer_id, 
        order.total
    )
    
    return {
        "order_id": order_id, 
        "message": "Order created successfully",
        "status": "processing"
    }

@app.get("/orders/{order_id}")
async def get_order(order_id: str):
    """Get order information"""
    # Get order logic here
    return {
        "order_id": order_id,
        "customer_id": "cust_123",
        "status": "completed"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

## Django Integration

### Basic Django Integration

```python
# settings.py
INSTALLED_APPS = [
    # ... other apps
    'your_app',
]

# your_app/events.py
from rhapsody_signal import EventDispatcher, Event

# Global event dispatcher
dispatcher = EventDispatcher()

# Events
class UserCreatedEvent(Event):
    def __init__(self, user_id: str, username: str, email: str):
        super().__init__()
        self.user_id = user_id
        self.username = username
        self.email = email

# your_app/subscribers.py
from rhapsody_signal import EventSubscriberInterface
from .events import UserCreatedEvent

class UserNotificationSubscriber(EventSubscriberInterface):
    def get_subscribed_events(self) -> dict:
        return {
            UserCreatedEvent: [self.on_user_created]
        }
    
    def on_user_created(self, event: UserCreatedEvent):
        print(f"Welcome notification sent to {event.username}")

# your_app/apps.py
from django.apps import AppConfig

class YourAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'your_app'
    
    def ready(self):
        # Register event subscribers when app is ready
        from .events import dispatcher
        from .subscribers import UserNotificationSubscriber
        
        dispatcher.add_subscriber(UserNotificationSubscriber())

# your_app/views.py
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from .events import dispatcher, UserCreatedEvent

@csrf_exempt
@require_http_methods(["POST"])
def create_user(request):
    """Create a new user"""
    try:
        data = json.loads(request.body)
        username = data.get('username')
        email = data.get('email')
        
        if not username or not email:
            return JsonResponse({'error': 'Invalid data'}, status=400)
        
        # Create user logic here
        user_id = "user_123"
        
        # Dispatch event
        event = UserCreatedEvent(user_id, username, email)
        dispatcher.dispatch(event)
        
        return JsonResponse({
            'user_id': user_id,
            'message': 'User created successfully'
        }, status=201)
        
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

# your_app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('users/', views.create_user, name='create_user'),
]
```

## Celery Integration

### Event Dispatching with Celery

```python
from celery import Celery
from rhapsody_signal import EventDispatcher, Event
import os

# Create Celery app
celery_app = Celery('tasks')
celery_app.config_from_object('celeryconfig')

# Create event dispatcher
dispatcher = EventDispatcher()

# Events
class DataProcessingEvent(Event):
    def __init__(self, task_id: str, data_size: int, priority: str = "normal"):
        super().__init__()
        self.task_id = task_id
        self.data_size = data_size
        self.priority = priority

class ProcessingCompletedEvent(Event):
    def __init__(self, task_id: str, result: str, processing_time: float):
        super().__init__()
        self.task_id = task_id
        self.result = result
        self.processing_time = processing_time

# Event listeners
def log_processing_start(event: DataProcessingEvent):
    print(f"Processing started for task {event.task_id}")

def update_metrics(event: DataProcessingEvent):
    print(f"Metrics updated for task {event.task_id}")

def notify_completion(event: ProcessingCompletedEvent):
    print(f"Processing completed for task {event.task_id} in {event.processing_time}s")

# Register listeners
dispatcher.add_listener(DataProcessingEvent, log_processing_start)
dispatcher.add_listener(DataProcessingEvent, update_metrics)
dispatcher.add_listener(ProcessingCompletedEvent, notify_completion)

@celery_app.task
def process_data(data: list):
    """Process data in background"""
    task_id = process_data.request.id
    
    # Dispatch processing start event
    start_event = DataProcessingEvent(task_id, len(data))
    dispatcher.dispatch(start_event)
    
    # Simulate processing
    import time
    start_time = time.time()
    
    # Your processing logic here
    result = f"Processed {len(data)} items"
    
    processing_time = time.time() - start_time
    
    # Dispatch completion event
    completion_event = ProcessingCompletedEvent(task_id, result, processing_time)
    dispatcher.dispatch(completion_event)
    
    return result

# Usage in web application
def trigger_data_processing(data: list):
    """Trigger data processing task"""
    task = process_data.delay(data)
    return {"task_id": task.id, "status": "processing"}

# celeryconfig.py
broker_url = 'redis://localhost:6379/0'
result_backend = 'redis://localhost:6379/0'
task_serializer = 'json'
result_serializer = 'json'
accept_content = ['json']
timezone = 'UTC'
enable_utc = True
```

## Testing Framework Integration

### Testing Flask Integration

```python
import pytest
from flask import Flask
from rhapsody_signal import EventDispatcher, Event
from unittest.mock import Mock, patch

# Test events
class TestEvent(Event):
    def __init__(self, test_data: str):
        super().__init__()
        self.test_data = test_data

# Test Flask app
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

# Tests
def test_flask_event_dispatching():
    """Test that Flask endpoints dispatch events correctly"""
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
        event = mock_listener.call_args[0][0]
        assert event.test_data == 'test_value'

def test_flask_event_subscribers():
    """Test Flask integration with event subscribers"""
    app, dispatcher = create_test_app()
    
    # Create mock subscriber
    mock_subscriber = Mock()
    mock_subscriber.get_subscribed_events.return_value = {
        TestEvent: [mock_subscriber.on_test_event]
    }
    mock_subscriber.on_test_event = Mock()
    
    dispatcher.add_subscriber(mock_subscriber)
    
    # Test client
    with app.test_client() as client:
        response = client.post('/test', json={'test_data': 'test_value'})
        
        assert response.status_code == 200
        
        # Verify subscriber was called
        mock_subscriber.on_test_event.assert_called_once()
```

### Testing FastAPI Integration

```python
import pytest
from fastapi.testclient import TestClient
from rhapsody_signal import EventDispatcher, Event
from unittest.mock import Mock

# Test FastAPI app
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class TestData(BaseModel):
    test_data: str

# Create test dispatcher
dispatcher = EventDispatcher()

class TestEvent(Event):
    def __init__(self, test_data: str):
        super().__init__()
        self.test_data = test_data

@app.post("/test")
async def test_endpoint(data: TestData):
    # Dispatch test event
    event = TestEvent(data.test_data)
    dispatcher.dispatch(event)
    
    return {"message": "Event dispatched"}

# Tests
def test_fastapi_event_dispatching():
    """Test that FastAPI endpoints dispatch events correctly"""
    # Create mock listener
    mock_listener = Mock()
    dispatcher.add_listener(TestEvent, mock_listener)
    
    # Test client
    client = TestClient(app)
    response = client.post("/test", json={"test_data": "test_value"})
    
    assert response.status_code == 200
    assert response.json()["message"] == "Event dispatched"
    
    # Verify event was dispatched
    mock_listener.assert_called_once()
    event = mock_listener.call_args[0][0]
    assert event.test_data == "test_value"

def test_fastapi_event_subscribers():
    """Test FastAPI integration with event subscribers"""
    # Create mock subscriber
    mock_subscriber = Mock()
    mock_subscriber.get_subscribed_events.return_value = {
        TestEvent: [mock_subscriber.on_test_event]
    }
    mock_subscriber.on_test_event = Mock()
    
    dispatcher.add_subscriber(mock_subscriber)
    
    # Test client
    client = TestClient(app)
    response = client.post("/test", json={"test_data": "test_value"})
    
    assert response.status_code == 200
    
    # Verify subscriber was called
    mock_subscriber.on_test_event.assert_called_once()
```

## Best Practices for Framework Integration

### 1. Dispatcher Lifecycle Management
- Create dispatchers early in application startup
- Use application factories for proper initialization
- Consider using dependency injection for dispatcher access
- Clean up dispatchers during application shutdown

### 2. Event Design for Web Applications
- Include request context in events (IP address, user agent, etc.)
- Use appropriate event names for web actions
- Consider event versioning for API changes
- Include all necessary data for event processing

### 3. Error Handling
- Always handle exceptions in event listeners
- Use try-catch blocks around event dispatching
- Consider implementing retry logic for failed events
- Log all event dispatching errors

### 4. Performance Considerations
- Use background tasks for non-critical events
- Consider async backends for high-traffic applications
- Implement event batching when appropriate
- Monitor event processing performance

### 5. Testing Strategies
- Mock event dispatchers in unit tests
- Test event dispatching in integration tests
- Verify event data and listener execution
- Test error scenarios and edge cases

## Next Steps

Now that you know how to integrate Rhapsody Signal with web frameworks, learn about:

- [Best Practices](./08-best-practices.md) - Advanced patterns and recommendations
- [Examples](./examples/) - Working examples for different use cases
- [Creating Custom Backends](./06-creating-custom-backends.md) - How to implement custom backend implementations

