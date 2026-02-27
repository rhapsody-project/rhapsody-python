ASGI Middleware
===============

Use the ASGI middleware to profile HTTP requests in FastAPI, Starlette,
or any ASGI-compatible framework.

```python
from rhapsody_performance.middleware.asgi import ProfilingMiddleware
from rhapsody_performance.config import ProfilingConfig
from rhapsody_performance.storage import FileProfileStore

store = FileProfileStore("/tmp/rhapsody-profiles")
config = ProfilingConfig(
    enabled=True,
    sample_rate=0.1,
    include_paths=["/api"],
    exclude_paths=["/health"],
)

app.add_middleware(ProfilingMiddleware, config=config, store=store)
```

The middleware attaches the `ProfileResult` to `scope["rhapsody.profile"]`.
