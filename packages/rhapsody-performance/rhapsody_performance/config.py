from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Iterable


@dataclass
class ProfilingConfig:
    enabled: bool = True
    sample_rate: float = 1.0
    include_paths: Iterable[str] = field(default_factory=list)
    exclude_paths: Iterable[str] = field(default_factory=list)
    use_cprofile: bool = True
    record_spans: bool = True

    def should_profile(self, path: str) -> bool:
        if not self.enabled:
            return False
        if self.exclude_paths and any(path.startswith(p) for p in self.exclude_paths):
            return False
        if self.include_paths and not any(
            path.startswith(p) for p in self.include_paths
        ):
            return False
        return random.random() <= self.sample_rate
