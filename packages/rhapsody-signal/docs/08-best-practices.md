# Best Practices

This guide covers best practices for using Rhapsody Signal effectively in production applications.

## Event Design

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

### Event Data
- Keep events focused on a single concern
- Include only necessary data
- Use appropriate data types
- Consider immutability for critical events

```python
class UserCreatedEvent(Event):
    def __init__(self, user_id: str, username: str, email: str):
        super().__init__()
        self.user_id = user_id
        self.username = username
        self.email = email
        # Don't include sensitive data like passwords
```

## Listener Implementation

### Error Handling
- Always handle exceptions gracefully
- Don't let listener errors affect other listeners
- Log errors appropriately
- Consider implementing retry logic

```python
def safe_listener(event: UserCreatedEvent):
    try:
        # Listener logic
        process_user_creation(event)
    except Exception as e:
        logger.error(f"Error in listener: {e}")
        # Don't re-raise - let other listeners continue
```

### Performance
- Keep listeners lightweight
- Use async processing for I/O operations
- Implement batching for high-volume events
- Monitor listener execution times

## Event Subscribers

### Organization
- Group related event handlers in single subscribers
- Use dependency injection for services
- Keep subscribers focused on single responsibility
- Consider using configuration files for complex subscribers

```python
class UserNotificationSubscriber(EventSubscriberInterface):
    def __init__(self, email_service: EmailService, notification_service: NotificationService):
        self.email_service = email_service
        self.notification_service = notification_service
    
    def get_subscribed_events(self) -> dict:
        return {
            UserCreatedEvent: [self.on_user_created],
            UserUpdatedEvent: [self.on_user_updated]
        }
```

## Backend Selection

### Choose Appropriate Backends
- **InProcessBackend**: For simple, synchronous processing
- **AsyncBackend**: For non-blocking operations
- **DatabaseBackend**: For audit trails and persistence
- **RedisBackend**: For distributed systems

### Multiple Backends
- Use different backends for different event types
- Consider event priorities and processing requirements
- Monitor backend performance and health

## Testing

### Mock Dispatchers
- Create mock dispatchers for testing
- Test event dispatching and listener execution
- Verify event data and propagation control
- Test error scenarios

```python
class MockEventDispatcher(EventDispatcher):
    def __init__(self):
        super().__init__()
        self.dispatched_events = []
    
    def dispatch(self, event: Event) -> Event:
        self.dispatched_events.append(event)
        return super().dispatch(event)
```

## Performance Optimization

### Event Batching
- Batch multiple events when possible
- Use appropriate batch sizes
- Consider timing and priority requirements

### Async Processing
- Use async backends for non-critical events
- Implement proper error handling for async operations
- Monitor async processing performance

## Monitoring and Debugging

### Logging
- Log all event dispatching activities
- Use appropriate log levels
- Include relevant context information
- Implement structured logging

### Metrics
- Track event processing performance
- Monitor listener execution times
- Track event volumes and patterns
- Implement health checks

## Security Considerations

### Event Validation
- Validate event data before processing
- Implement access controls for sensitive events
- Audit event processing activities
- Consider event encryption for sensitive data

### Error Handling
- Don't expose internal errors to external systems
- Implement proper error logging and monitoring
- Consider implementing circuit breakers for critical systems

## Production Deployment

### Configuration
- Use environment-based configuration
- Implement proper error handling and retry logic
- Monitor system resources and performance
- Implement graceful shutdown procedures

### Scaling
- Use appropriate backends for your scale
- Consider event partitioning and routing
- Implement load balancing for high-traffic systems
- Monitor and optimize performance bottlenecks

## Common Anti-Patterns

### Avoid These Practices
- **Circular Dependencies**: Don't create circular event chains
- **Heavy Listeners**: Don't put heavy processing in listeners
- **Synchronous I/O**: Don't block on I/O operations in listeners
- **Global State**: Don't rely on global state in event processing
- **Error Swallowing**: Don't silently ignore errors in listeners

### Better Alternatives
- **Event Chaining**: Use event sequences for complex workflows
- **Async Processing**: Use background tasks for heavy operations
- **Service Integration**: Integrate with proper service layers
- **Dependency Injection**: Use proper dependency management
- **Comprehensive Logging**: Log all errors and important events

## Next Steps

- Review the [Examples](./examples/) for practical implementations
- Explore [Framework Integration](./07-framework-integration.md) for web applications
- Learn about [Creating Custom Backends](./06-creating-custom-backends.md) for advanced use cases

