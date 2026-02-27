# Rhapsody Audit

A Python library providing abstract audit functionality that can be extended by other projects. This library was converted from the original PHP Symfony bundle and provides the foundation for building audit systems.

See `docs/overview.md` and `docs/usage.md` for implementation guidance.

## Overview

Rhapsody Audit provides abstract models, schemas, and services for audit logging systems. It defines the structure and interfaces that concrete implementations can extend to build their own audit functionality. The library follows the principle of providing reusable components without imposing specific database or framework choices.

## Features

- **Abstract Models**: Base classes that define audit record structure
- **Pydantic Schemas**: Request/response validation schemas
- **Audit Contexts**: Built-in security/error contexts matching the PHP bundle
- **Service Interfaces**: Abstract services for audit operations
- **Repository Pattern**: Abstract data access interfaces
- **Event & Bucket Types**: Lightweight audit event and date grouping helpers
- **FastAPI Templates**: Controller templates for API endpoints
- **Comprehensive Testing**: Test coverage for all abstract components

## Architecture

The library provides abstract components that can be extended:

```
rhapsody_audit/
├── models/          # Abstract base models
├── schemas/         # Pydantic validation schemas
├── services/        # Abstract service interfaces
├── repositories/    # Abstract repository interfaces
├── controllers/     # FastAPI controller templates
└── tests/          # Test suite for abstract components
```

## Models

### Abstract Base Models

- **BaseModel**: Common interface for all models
- **RhapsodyAuditBase**: Abstract audit record structure

### Pydantic Schemas

- **Audit**: Main audit record schema
- **AuditContext**: Context grouping schema
- **AuthenticationAuditContext**: Authentication event context
- **AuthenticationFailureAuditContext**: Authentication failure context
- **ErrorAuditContext**: Error context for exceptions
- **AuditMessage**: Message content schema
- **AuditSubject**: Subject entity schema
- **AuditBucket**: Date-based grouping container

## Usage

### Extending the Library

```python
from rhapsody_audit.models.audit import RhapsodyAuditBase
from rhapsody_audit.schemas import Audit, AuditContext
from rhapsody_audit.services.audit_manager import AuditManager

# Create concrete implementation
class MyAuditModel(RhapsodyAuditBase):
    # Implement abstract methods
    pass

# Use the audit manager
audit_manager = AuditManager()
audit = audit_manager.create_audit_with_context(
    name="User action",
    username="user123",
    context_object=some_object,
    group="user_management"
)
```

### Error & Security Contexts

```python
from rhapsody_audit.schemas import (
    AuthenticationFailureAuditContext,
    ErrorAuditContext,
)

auth_failure = AuthenticationFailureAuditContext.from_exception(Exception("bad creds"))
error_context = ErrorAuditContext.from_exception(RuntimeError("boom"))
```

### Implementing Controllers

```python
from rhapsody_audit.controllers.audit_controller import router as base_router

# Extend the base router with your implementation
@base_router.get("/{audit_id}")
async def get_audit(audit_id: int):
    # Your concrete implementation here
    pass
```

## Installation

1. Install the library:
```bash
pip install rhapsody-audit
```

2. Import and extend the components you need

## Testing

The library includes comprehensive tests for all abstract components:

```bash
pytest --cov=rhapsody_audit
```

## Development

### Code Style

- Follows PEP 8
- Uses type hints throughout
- Comprehensive docstrings
- Self-documenting function names

### Testing Strategy

- Function-based tests (not class-based)
- Arrange-Act-Assert pattern
- Factory Boy for test data
- 90%+ coverage target

## Migration from PHP

This Python library maintains compatibility with the original PHP version:

### Key Differences

1. **Abstract vs Concrete**: Provides interfaces rather than implementations
2. **Framework Agnostic**: No specific database or framework requirements
3. **Extensible**: Designed to be extended by concrete implementations

### Preserved Concepts

- Audit record structure
- Context grouping system
- Message and subject patterns
- Authentication failure and error context helpers
- Repository pattern
- Service layer architecture

## License

MIT License - see LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## Authors

- Sean Quinn (original PHP version)
- Rhapsody Project contributors

## Version History

- **1.0.0**: Initial Python conversion from PHP Symfony bundle
- Provides abstract foundation for audit systems
- Maintains backward compatibility with original audit concepts 
