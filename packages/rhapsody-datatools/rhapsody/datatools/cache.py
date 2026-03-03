from typing import Any


class Cache:
    """An in-memory cache for objects, backed by a ``dict``.
    """

    def __init__(self):
        self._cache = dict()

    def __contains__(self, item):
        return item in self._cache.keys()

    def __len__(self):
        return self.count()

    def add(self, key, value, overwrite=True):
        """Add a data object to the data object cache with the given ``key``."""
        if not overwrite and key in self._cache:
            raise RuntimeError(
                f"Unable to add: '{repr(value)}' with the ID: '{key}'. "
                f"An object already exists in the cache with that identifier. "
                f"Please choose a different identifier."
            )
        self._cache[key] = value

    def append(self, key, value):
        self.add(key, value)

    def clear(self) -> None:
        self._cache.clear()

    def count(self) -> int:
        """Return the number of items in the cache."""
        return len(self._cache)

    def get(self, key) -> Any:
        """Return a ``ObjectDefinition`` registered to ``key`` from the cache."""
        return self._cache.get(key, None)

    def has(self, key) -> bool:
        return key in self._cache.keys()
