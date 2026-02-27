# Rhapsody Audit Usage

This document shows how to build a concrete audit service using the base
Rhapsody Audit types and interfaces.

## Create an Audit Record

```python
from rhapsody_audit.services import AuditManager

manager = AuditManager()
audit = manager.audit("user.login", "sean")
```

## Build an Audit Context

```python
from rhapsody_audit.schemas import AuditContext

class LoginEvent:
    pass

context = AuditContext.from_object(LoginEvent(), group="security")
```

## Record an Authentication Failure

```python
from rhapsody_audit.schemas import AuthenticationFailureAuditContext

try:
    raise ValueError("Invalid credentials")
except ValueError as exc:
    context = AuthenticationFailureAuditContext.from_exception(exc)
```

## Repository-Backed Manager

```python
from rhapsody_audit.services import RhapsodyAuditManagerBase

class MyRepository:
    # Implement AuditRepository methods.
    ...

manager = RhapsodyAuditManagerBase(repository=MyRepository())
audit = manager.create_audit_with_context(
    name="user.password.change",
    username="sean",
    context_object={"action": "password_change"},
    group="security",
    message_text="Password updated",
)
```

## Group Audits by Date

```python
from datetime import datetime
from rhapsody_audit.schemas import AuditBucket, Audit

bucket = AuditBucket(date=datetime.utcnow())
bucket.add_audit(Audit(name="example"))
```
