from typing import Any


class Cache:
    """An in-memory cache for objects, backed by a ``dict``."""

    def __init__(self) -> None:
        self._cache: dict[Any, Any] = dict()

    def __contains__(self, item: Any) -> bool:
        return item in self._cache.keys()

    def __len__(self) -> int:
        return self.count()

    def add(self, key: Any, value: Any, overwrite: bool = True) -> None:
        """Add a data object to the data object cache with the given ``key``."""
        if not overwrite and key in self._cache:
            raise RuntimeError(
                f"Unable to add: '{repr(value)}' with the ID: '{key}'. "
                f"An object already exists in the cache with that identifier. "
                f"Please choose a different identifier."
            )
        self._cache[key] = value

    def append(self, key: Any, value: Any) -> None:
        self.add(key, value)

    def clear(self) -> None:
        self._cache.clear()

    def count(self) -> int:
        """Return the number of items in the cache."""
        return len(self._cache)

    def get(self, key: Any) -> Any:
        """Return a ``ObjectDefinition`` registered to ``key`` from the cache."""
        return self._cache.get(key, None)

    def has(self, key: Any) -> bool:
        return key in self._cache.keys()
