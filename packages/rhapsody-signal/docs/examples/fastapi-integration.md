# FastAPI Integration Examples

This document provides practical examples of integrating Rhapsody Signal with FastAPI applications.

## Basic FastAPI Integration

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from rhapsody_signal import EventDispatcher, Event

app = FastAPI(title="Event-Driven API")

# Create event dispatcher
dispatcher = EventDispatcher()

# Pydantic models
class UserCreate(BaseModel):
    username: str
    email: str
    password: str

# Events
class UserCreatedEvent(Event):
    def __init__(self, user_id: str, username: str, email: str):
        super().__init__()
        self.user_id = user_id
        self.username = username
        self.email = email

# Event listeners
def log_user_creation(event: UserCreatedEvent):
    print(f"User created: {event.username} with ID {event.user_id}")

def send_welcome_email(event: UserCreatedEvent):
    print(f"Welcome email sent to {event.email}")

# Register listeners
dispatcher.add_listener(UserCreatedEvent, log_user_creation)
dispatcher.add_listener(UserCreatedEvent, send_welcome_email)

@app.post("/users", status_code=201)
async def create_user(user: UserCreate):
    """Create a new user"""
    # Create user logic here
    user_id = "user_123"
    
    # Dispatch event
    event = UserCreatedEvent(user_id, user.username, user.email)
    dispatcher.dispatch(event)
    
    return {"user_id": user_id, "message": "User created successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

## FastAPI with Dependency Injection

```python
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from rhapsody_signal import EventDispatcher, Event, EventSubscriberInterface
from typing import Optional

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
        print(f"Welcome notification sent to {event.username} at {event.email}")
    
    def on_user_updated(self, event: UserUpdatedEvent):
        if 'email' in event.updated_fields:
            print(f"Profile update notification sent to {event.updated_fields['email']}")

# Dependency injection
def get_event_dispatcher() -> EventDispatcher:
    """Dependency to get event dispatcher"""
    dispatcher = EventDispatcher()
    
    # Register subscribers
    dispatcher.add_subscriber(UserNotificationSubscriber())
    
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

## FastAPI with Background Tasks

```python
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from rhapsody_signal import EventDispatcher, Event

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

# Register listeners
dispatcher.add_listener(OrderEvent, process_order_inventory)
dispatcher.add_listener(OrderEvent, send_order_confirmation)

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

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

## Testing FastAPI Integration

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

## Complete FastAPI Application

```python
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel
from rhapsody_signal import EventDispatcher, Event, EventSubscriberInterface
from typing import Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Complete Event-Driven API")

# Pydantic models
class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserUpdate(BaseModel):
    email: Optional[str] = None
    full_name: Optional[str] = None

class OrderCreate(BaseModel):
    customer_id: str
    items: list
    total: float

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

class OrderCreatedEvent(Event):
    def __init__(self, order_id: str, customer_id: str, total: float):
        super().__init__()
        self.order_id = order_id
        self.customer_id = customer_id
        self.total = total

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

class OrderProcessingSubscriber(EventSubscriberInterface):
    def get_subscribed_events(self) -> dict:
        return {
            OrderCreatedEvent: [self.on_order_created]
        }
    
    def on_order_created(self, event: OrderCreatedEvent):
        logger.info(f"Processing order {event.order_id} for customer {event.customer_id}")

# Dependency injection
def get_event_dispatcher() -> EventDispatcher:
    """Dependency to get event dispatcher"""
    dispatcher = EventDispatcher()
    
    # Register subscribers
    dispatcher.add_subscriber(UserNotificationSubscriber())
    dispatcher.add_subscriber(OrderProcessingSubscriber())
    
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

@app.post("/orders", status_code=201)
async def create_order(
    order: OrderCreate, 
    background_tasks: BackgroundTasks,
    dispatcher: EventDispatcher = Depends(get_event_dispatcher)
):
    """Create a new order"""
    # Create order logic here
    order_id = "order_123"
    
    # Dispatch event in background
    background_tasks.add_task(
        lambda: dispatcher.dispatch(OrderCreatedEvent(order_id, order.customer_id, order.total))
    )
    
    return {
        "order_id": order_id, 
        "message": "Order created successfully",
        "status": "processing"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

## Best Practices for FastAPI Integration

1. **Use Dependency Injection**: Inject event dispatchers as dependencies
2. **Background Tasks**: Use FastAPI's background tasks for non-critical events
3. **Async Support**: Leverage FastAPI's async capabilities
4. **Pydantic Integration**: Use Pydantic models for event data validation
5. **Error Handling**: Implement proper error handling in event listeners

## Next Steps

- Explore [Flask Integration Examples](./flask-integration.md)
- Review [Standard Python Examples](./standard-python.md)
- Learn about [Framework Integration](./../07-framework-integration.md)

