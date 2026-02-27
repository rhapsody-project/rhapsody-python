cProfile Output
===============

Profiles are stored as `.prof` files that can be inspected with the standard
library or third-party tools.

Using pstats
------------
```bash
python -m pstats /tmp/rhapsody-profiles/profile-demo-work-*.prof
```

Using snakeviz
--------------
```bash
pip install snakeviz
snakeviz /tmp/rhapsody-profiles/profile-demo-work-*.prof
```
