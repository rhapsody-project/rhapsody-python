# Dispatching Events

This guide covers how to dispatch events using the Rhapsody Signal framework. You'll learn different dispatching strategies, backend selection, error handling, and best practices for event dispatching.

## Basic Event Dispatching

The simplest way to dispatch an event is to call the `dispatch` method:

```python
from rhapsody_signal import EventDispatcher, Event

class UserCreatedEvent(Event):
    def __init__(self, user_id: str, username: str):
        super().__init__()
        self.user_id = user_id
        self.username = username

# Create dispatcher and event
dispatcher = EventDispatcher()
event = UserCreatedEvent("123", "john_doe")

# Dispatch the event
dispatcher.dispatch(event)
```

## Dispatching to Specific Backends

You can control which backends receive the event:

```python
from rhapsody_signal import EventDispatcher, InProcessBackend

# Create dispatcher with multiple backends
dispatcher = EventDispatcher()
dispatcher.add_backend('primary', InProcessBackend())
dispatcher.add_backend('audit', AuditBackend())
dispatcher.add_backend('metrics', MetricsBackend())

# Dispatch to all backends (default behavior)
dispatcher.dispatch(event)

# Dispatch to specific backends only
dispatcher.dispatch(event, backends=['primary', 'audit'])

# Dispatch to a single backend
dispatcher.dispatch(event, backends='metrics')
```

## Event Dispatching Strategies

### Immediate Dispatching

Events are processed immediately in the current thread:

```python
def create_user(username: str, email: str) -> str:
    """Create user and dispatch event immediately"""
    user_id = "user_123"
    
    # Dispatch event immediately
    event = UserCreatedEvent(user_id, username)
    dispatcher.dispatch(event)
    
    return user_id
```

### Conditional Dispatching

Only dispatch events under certain conditions:

```python
def update_user(user_id: str, **updates) -> bool:
    """Update user and conditionally dispatch event"""
    # Perform update
    success = perform_update(user_id, updates)
    
    if success and updates:  # Only dispatch if update was successful and had changes
        event = UserUpdatedEvent(user_id, updates)
        dispatcher.dispatch(event)
    
    return success
```

### Batch Dispatching

Collect multiple events and dispatch them together:

```python
class EventBatch:
    def __init__(self, dispatcher: EventDispatcher):
        self.dispatcher = dispatcher
        self.events = []
    
    def add_event(self, event: Event) -> None:
        """Add an event to the batch"""
        self.events.append(event)
    
    def dispatch_all(self) -> None:
        """Dispatch all collected events"""
        for event in self.events:
            self.dispatcher.dispatch(event)
        self.events.clear()

# Usage
batch = EventBatch(dispatcher)

# Add multiple events
batch.add_event(UserCreatedEvent("123", "john"))
batch.add_event(UserCreatedEvent("124", "jane"))
batch.add_event(UserCreatedEvent("125", "bob"))

# Dispatch all at once
batch.dispatch_all()
```

### Async Dispatching

Dispatch events asynchronously for non-blocking operation:

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor

class AsyncEventDispatcher:
    def __init__(self, dispatcher: EventDispatcher):
        self.dispatcher = dispatcher
        self.executor = ThreadPoolExecutor(max_workers=4)
    
    async def dispatch_async(self, event: Event) -> None:
        """Dispatch event asynchronously"""
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(self.executor, self.dispatcher.dispatch, event)

# Usage
async def create_user_async(username: str):
    user_id = "user_123"
    
    # Dispatch event asynchronously
    event = UserCreatedEvent(user_id, username)
    await async_dispatcher.dispatch_async(event)
    
    return user_id
```

## Error Handling in Event Dispatching

### Basic Error Handling

Wrap event dispatching in try-catch blocks:

```python
def safe_dispatch(dispatcher: EventDispatcher, event: Event) -> bool:
    """Safely dispatch an event with error handling"""
    try:
        dispatcher.dispatch(event)
        return True
    except Exception as e:
        print(f"Error dispatching event {event.__class__.__name__}: {e}")
        return False

# Usage
success = safe_dispatch(dispatcher, event)
if not success:
    # Handle dispatch failure
    log_dispatch_failure(event)
```

### Error Event Dispatching

Dispatch error events when dispatching fails:

```python
class EventDispatchErrorEvent(Event):
    def __init__(self, original_event: Event, error: Exception):
        super().__init__()
        self.original_event = original_event
        self.error = error
        self.timestamp = datetime.now()

def dispatch_with_error_handling(dispatcher: EventDispatcher, event: Event) -> None:
    """Dispatch event with comprehensive error handling"""
    try:
        dispatcher.dispatch(event)
    except Exception as e:
        # Dispatch error event
        error_event = EventDispatchErrorEvent(event, e)
        try:
            dispatcher.dispatch(error_event)
        except Exception as error_e:
            # Log error event dispatch failure
            print(f"Failed to dispatch error event: {error_e}")
        
        # Re-raise or handle the original error
        raise
```

### Retry Logic

Implement retry logic for failed event dispatches:

```python
import time
from typing import Callable, Optional

def dispatch_with_retry(
    dispatcher: EventDispatcher, 
    event: Event, 
    max_retries: int = 3,
    delay: float = 1.0,
    backoff_factor: float = 2.0
) -> bool:
    """Dispatch event with retry logic"""
    
    for attempt in range(max_retries):
        try:
            dispatcher.dispatch(event)
            return True
        except Exception as e:
            if attempt == max_retries - 1:
                print(f"Failed to dispatch event after {max_retries} attempts: {e}")
                return False
            
            # Wait before retry with exponential backoff
            wait_time = delay * (backoff_factor ** attempt)
            time.sleep(wait_time)
    
    return False

# Usage
success = dispatch_with_retry(dispatcher, event, max_retries=5, delay=0.5)
```

## Event Propagation Control

### Stopping Event Propagation

Listeners can stop event propagation:

```python
def user_logger(event: UserCreatedEvent):
    """Log user creation and stop propagation if user is admin"""
    print(f"User {event.username} created")
    
    if event.username == 'admin':
        event.stop_propagation()
        print("Admin user creation logged, propagation stopped")

def user_notifier(event: UserCreatedEvent):
    """Send notification only if propagation wasn't stopped"""
    if event.is_propagation_stopped():
        print("Propagation stopped, skipping notification")
        return
    
    send_welcome_email(event.username)

# Register listeners
dispatcher.add_listener(UserCreatedEvent, user_logger)
dispatcher.add_listener(UserCreatedEvent, user_notifier)

# Dispatch event
event = UserCreatedEvent("123", "admin")
dispatcher.dispatch(event)
# Output: User admin created
#         Admin user creation logged, propagation stopped
#         (user_notifier won't execute)
```

## Event Dispatching in Different Contexts

### Web Application Context

Dispatch events in web request handlers:

```python
from flask import Flask, request, jsonify
from rhapsody_signal import EventDispatcher, Event

app = Flask(__name__)
dispatcher = EventDispatcher()

class UserRegistrationEvent(Event):
    def __init__(self, user_data: dict, ip_address: str):
        super().__init__()
        self.user_data = user_data
        self.ip_address = ip_address

@app.route('/users', methods=['POST'])
def create_user():
    user_data = request.get_json()
    
    # Create user logic
    user_id = create_user_in_database(user_data)
    
    # Dispatch event with request context
    event = UserRegistrationEvent(user_data, request.remote_addr)
    dispatcher.dispatch(event)
    
    return jsonify({'user_id': user_id}), 201
```

### Background Task Context

Dispatch events in background tasks:

```python
from celery import Celery
from rhapsody_signal import EventDispatcher, Event

celery_app = Celery('tasks')
dispatcher = EventDispatcher()

class DataProcessingEvent(Event):
    def __init__(self, task_id: str, data_size: int):
        super().__init__()
        self.task_id = task_id
        self.data_size = data_size

@celery_app.task
def process_data(data: list):
    task_id = process_data.request.id
    
    # Process data
    result = perform_data_processing(data)
    
    # Dispatch completion event
    event = DataProcessingEvent(task_id, len(data))
    dispatcher.dispatch(event)
    
    return result
```

### Database Transaction Context

Dispatch events after successful database operations:

```python
from contextlib import contextmanager
from rhapsody_signal import EventDispatcher, Event

@contextmanager
def transaction_with_events(dispatcher: EventDispatcher):
    """Context manager for database transactions with event dispatching"""
    events = []
    
    try:
        yield events
        # Commit transaction
        commit_transaction()
        
        # Dispatch all events after successful commit
        for event in events:
            dispatcher.dispatch(event)
            
    except Exception as e:
        # Rollback transaction
        rollback_transaction()
        raise

# Usage
with transaction_with_events(dispatcher) as events:
    # Perform database operations
    user_id = create_user_in_db("john_doe")
    
    # Add events to be dispatched after commit
    events.append(UserCreatedEvent(user_id, "john_doe"))
    events.append(UserProfileCreatedEvent(user_id))
```

## Performance Optimization

### Event Batching

Batch multiple events for better performance:

```python
class EventBatcher:
    def __init__(self, dispatcher: EventDispatcher, batch_size: int = 100):
        self.dispatcher = dispatcher
        self.batch_size = batch_size
        self.events = []
    
    def add_event(self, event: Event) -> None:
        """Add event to batch"""
        self.events.append(event)
        
        # Dispatch batch if it reaches the size limit
        if len(self.events) >= self.batch_size:
            self.dispatch_batch()
    
    def dispatch_batch(self) -> None:
        """Dispatch current batch of events"""
        if not self.events:
            return
        
        # Dispatch all events in batch
        for event in self.events:
            self.dispatcher.dispatch(event)
        
        # Clear batch
        self.events.clear()
    
    def flush(self) -> None:
        """Force dispatch of remaining events"""
        self.dispatch_batch()

# Usage
batcher = EventBatcher(dispatcher, batch_size=50)

# Add events (they'll be batched)
for i in range(100):
    event = UserActionEvent(f"user_{i}", "login")
    batcher.add_event(event)

# Flush remaining events
batcher.flush()
```

### Priority-Based Dispatching

Use event priorities for better processing order:

```python
def dispatch_with_priority(dispatcher: EventDispatcher, event: Event, priority: int = 0) -> None:
    """Dispatch event with priority"""
    # Add priority information to event
    event.set_data('priority', priority)
    
    # Dispatch to priority-aware backend
    dispatcher.dispatch(event, backends=['priority'])

# Usage
# High priority events
dispatch_with_priority(dispatcher, CriticalSystemEvent(), priority=100)

# Normal priority events
dispatch_with_priority(dispatcher, UserActionEvent(), priority=50)

# Low priority events
dispatch_with_priority(dispatcher, LoggingEvent(), priority=10)
```

## Monitoring and Logging

### Event Dispatching Metrics

Track event dispatching performance:

```python
import time
from typing import Dict, List

class EventMetrics:
    def __init__(self):
        self.dispatch_times: Dict[str, List[float]] = {}
        self.dispatch_counts: Dict[str, int] = {}
        self.errors: Dict[str, int] = {}
    
    def record_dispatch(self, event_type: str, duration: float, success: bool) -> None:
        """Record dispatch metrics"""
        if event_type not in self.dispatch_times:
            self.dispatch_times[event_type] = []
            self.dispatch_counts[event_type] = 0
            self.errors[event_type] = 0
        
        self.dispatch_times[event_type].append(duration)
        self.dispatch_counts[event_type] += 1
        
        if not success:
            self.errors[event_type] += 1
    
    def get_stats(self, event_type: str) -> Dict:
        """Get statistics for an event type"""
        if event_type not in self.dispatch_times:
            return {}
        
        times = self.dispatch_times[event_type]
        return {
            'total_dispatches': self.dispatch_counts[event_type],
            'total_errors': self.errors[event_type],
            'avg_duration': sum(times) / len(times),
            'min_duration': min(times),
            'max_duration': max(times)
        }

# Usage with dispatcher
metrics = EventMetrics()

def dispatch_with_metrics(dispatcher: EventDispatcher, event: Event) -> None:
    """Dispatch event with metrics tracking"""
    start_time = time.time()
    
    try:
        dispatcher.dispatch(event)
        success = True
    except Exception as e:
        success = False
        raise
    finally:
        duration = time.time() - start_time
        event_type = event.__class__.__name__
        metrics.record_dispatch(event_type, duration, success)

# Get metrics
user_event_stats = metrics.get_stats('UserCreatedEvent')
print(f"User events: {user_event_stats}")
```

## Complete Example

Here's a complete example showing comprehensive event dispatching:

```python
from rhapsody_signal import EventDispatcher, Event, EventSubscriberInterface
from typing import List, Dict, Optional
import time
import logging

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

class UserProfileCreatedEvent(Event):
    def __init__(self, user_id: str):
        super().__init__()
        self.user_id = user_id

class WelcomeEmailSentEvent(Event):
    def __init__(self, user_id: str, email: str):
        super().__init__()
        self.user_id = user_id
        self.email = email

# Event subscriber
class UserEventSubscriber(EventSubscriberInterface):
    def get_subscribed_events(self) -> dict:
        return {
            UserCreatedEvent: [self.on_user_created],
            UserProfileCreatedEvent: [self.on_profile_created],
            WelcomeEmailSentEvent: [self.on_welcome_sent]
        }
    
    def on_user_created(self, event: UserCreatedEvent):
        logger.info(f"User {event.username} created with ID {event.user_id}")
    
    def on_profile_created(self, event: UserProfileCreatedEvent):
        logger.info(f"Profile created for user {event.user_id}")
    
    def on_welcome_sent(self, event: WelcomeEmailSentEvent):
        logger.info(f"Welcome email sent to {event.email}")

# Enhanced event dispatcher with metrics
class MetricsEventDispatcher:
    def __init__(self, dispatcher: EventDispatcher):
        self.dispatcher = dispatcher
        self.metrics = EventMetrics()
    
    def dispatch(self, event: Event, **kwargs) -> Event:
        """Dispatch event with metrics tracking"""
        start_time = time.time()
        event_type = event.__class__.__name__
        
        try:
            result = self.dispatcher.dispatch(event, **kwargs)
            self.metrics.record_dispatch(event_type, time.time() - start_time, True)
            return result
        except Exception as e:
            self.metrics.record_dispatch(event_type, time.time() - start_time, False)
            logger.error(f"Error dispatching {event_type}: {e}")
            raise

# User service with event dispatching
class UserService:
    def __init__(self, dispatcher: MetricsEventDispatcher):
        self.dispatcher = dispatcher
    
    def create_user(self, username: str, email: str) -> str:
        """Create user and dispatch events"""
        try:
            # Create user logic
            user_id = self._generate_user_id()
            
            # Dispatch user created event
            user_event = UserCreatedEvent(user_id, username, email)
            self.dispatcher.dispatch(user_event)
            
            # Create user profile
            self._create_user_profile(user_id)
            
            # Dispatch profile created event
            profile_event = UserProfileCreatedEvent(user_id)
            self.dispatcher.dispatch(profile_event)
            
            # Send welcome email
            self._send_welcome_email(user_id, email)
            
            # Dispatch welcome email sent event
            welcome_event = WelcomeEmailSentEvent(user_id, email)
            self.dispatcher.dispatch(welcome_event)
            
            return user_id
            
        except Exception as e:
            logger.error(f"Error creating user {username}: {e}")
            raise
    
    def _generate_user_id(self) -> str:
        return f"user_{int(time.time())}"
    
    def _create_user_profile(self, user_id: str) -> None:
        # Profile creation logic
        time.sleep(0.1)  # Simulate work
    
    def _send_welcome_email(self, user_id: str, email: str) -> None:
        # Email sending logic
        time.sleep(0.2)  # Simulate work

# Main application
def main():
    # Create dispatcher
    base_dispatcher = EventDispatcher()
    metrics_dispatcher = MetricsEventDispatcher(base_dispatcher)
    
    # Add event subscriber
    subscriber = UserEventSubscriber()
    base_dispatcher.add_subscriber(subscriber)
    
    # Create user service
    user_service = UserService(metrics_dispatcher)
    
    # Create users
    users = [
        ("john_doe", "john@example.com"),
        ("jane_smith", "jane@example.com"),
        ("bob_wilson", "bob@example.com")
    ]
    
    for username, email in users:
        try:
            user_id = user_service.create_user(username, email)
            logger.info(f"Successfully created user: {user_id}")
        except Exception as e:
            logger.error(f"Failed to create user {username}: {e}")
    
    # Print metrics
    logger.info("Event dispatching metrics:")
    for event_type in ['UserCreatedEvent', 'UserProfileCreatedEvent', 'WelcomeEmailSentEvent']:
        stats = metrics_dispatcher.metrics.get_stats(event_type)
        logger.info(f"{event_type}: {stats}")

if __name__ == "__main__":
    main()
```

## Best Practices

### Event Design
- Keep events focused and single-purpose
- Include all necessary data for listeners
- Use descriptive event names
- Consider event versioning for long-lived applications

### Dispatching Strategy
- Choose appropriate dispatching timing (immediate vs. deferred)
- Use conditional dispatching to avoid unnecessary events
- Implement proper error handling and retry logic
- Consider performance implications of event batching

### Monitoring and Debugging
- Track event dispatching metrics
- Log all event dispatching activities
- Implement comprehensive error handling
- Monitor event processing performance

## Next Steps

Now that you know how to dispatch events, learn about:

- [Subscribing to Events](./05-subscribing-to-events.md) - How to listen for and handle events
- [Creating Custom Backends](./06-creating-custom-backends.md) - How to implement custom backend implementations
- [Framework Integration](./07-framework-integration.md) - How to integrate with Flask, FastAPI, and other frameworks

