from __future__ import annotations

import cProfile
import os
import pathlib
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Protocol


class ProfileStore(Protocol):
    def save(self, profile: cProfile.Profile | None, name: str) -> str | None: ...


@dataclass
class FileProfileStore:
    output_dir: str
    prefix: str = "profile"
    suffix: str = ".prof"

    def save(self, profile: cProfile.Profile | None, name: str) -> str | None:
        if profile is None:
            return None
        output_path = pathlib.Path(self.output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        pid = os.getpid()
        safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in name)
        filename = f"{self.prefix}-{safe_name}-{timestamp}-{pid}{self.suffix}"
        file_path = output_path / filename
        profile.dump_stats(str(file_path))
        return str(file_path)


class NullProfileStore:
    def save(self, profile: cProfile.Profile | None, name: str) -> str | None:
        return None
