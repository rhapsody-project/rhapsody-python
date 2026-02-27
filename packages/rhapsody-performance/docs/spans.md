Spans
=====

Spans provide lightweight timing for blocks of work. They are recorded even
when cProfile is disabled.

```python
from rhapsody_performance.profiler import Profiler, ProfilerConfig

profiler = Profiler(ProfilerConfig(record_spans=True, use_cprofile=False))

session = profiler.session("cron-job")
session.start()

with session.span("fetch-data"):
    ...

with session.span("transform", {"stage": "normalize"}):
    ...

result = session.stop()
for span in result.spans:
    print(span.name, span.duration)
```
