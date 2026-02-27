WSGI Middleware
===============

Use the WSGI middleware for Flask, Django (WSGI), or other WSGI apps.

```python
from rhapsody_performance.middleware.wsgi import ProfilingMiddleware
from rhapsody_performance.config import ProfilingConfig
from rhapsody_performance.storage import FileProfileStore

store = FileProfileStore("/tmp/rhapsody-profiles")
config = ProfilingConfig(enabled=True, sample_rate=0.05)

app.wsgi_app = ProfilingMiddleware(app.wsgi_app, config=config, store=store)
```

The middleware attaches the `ProfileResult` to `environ["rhapsody.profile"]`.
