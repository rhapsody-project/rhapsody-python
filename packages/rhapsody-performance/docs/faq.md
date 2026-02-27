FAQ
===

Does this replace full APM tooling?
----------------------------------
No. It is a lightweight profiling toolkit meant for local or targeted
performance debugging.

Can I profile only a subset of requests?
----------------------------------------
Yes. Use `ProfilingConfig.sample_rate`, `include_paths`, and `exclude_paths`.

Does it add runtime overhead?
-----------------------------
Yes. When enabled, there is overhead from cProfile and span recording. Use
sampling or disable cProfile in production.
