Getting Started
===============

Install
-------
```bash
uv add rhapsody-performance
```

Optional extras:
```bash
uv add "rhapsody-performance[pyinstrument,yappi]"
```

Quick Example
-------------
```python
from rhapsody_performance.profiler import Profiler, ProfilerConfig
from rhapsody_performance.storage import FileProfileStore

store = FileProfileStore(output_dir="/tmp/rhapsody-profiles")
profiler = Profiler(
    config=ProfilerConfig(enabled=True, record_spans=True, use_cprofile=True),
    store=store,
)

session = profiler.session("demo-work")
session.start()
with session.span("load-config"):
    ...
with session.span("expensive-call", {"source": "cache"}):
    ...
result = session.stop()
print(result.as_dict())
```
