import logging
from typing import Any


class BaseParser:
    """The base parser that all other parsers inherit from."""

    def __init__(self) -> None:
        #: The array of parsed attributes.
        self.attributes: dict[str, Any] = dict()

        #: An associative array of attribute case-insensitive key values to the
        #: name indices of the attributes stored in the <tt>attributes</tt> array.
        self.attributes_map: dict[str, str] = dict()

        self._log: logging.Logger | None = None

    def is_valid(self, value: Any) -> None:
        raise NotImplementedError(
            f"{type(self).__name__} must implement is_valid(value)."
        )

    def get_attribute(self, name: str, default: Any = None) -> Any:
        key = name.strip().lower()
        if key in self.attributes_map:
            attr_name = self.attributes_map[key]
            return self.attributes.get(attr_name)
        return default

    def get_attributes(self) -> dict[str, Any]:
        return self.attributes

    def get_boolean_attribute(self, name: str) -> bool:
        booleans = {"true": True, "yes": True, "false": False, "no": False}
        value = self.get_attribute(name)
        if isinstance(value, str):
            bool_value = value.strip().lower()
            if not isinstance(value, bool) and bool_value in booleans:  # type: ignore[unreachable]
                return booleans[bool_value]
        return value if isinstance(value, bool) else False

    @property
    def log(self) -> logging.Logger:
        if self._log is None:
            self._log = logging.Logger(type(self).__qualname__)
        return self._log

    def has_attribute(self, name: str) -> bool:
        key = name.strip().lower()
        return key in self.attributes_map

    def parse(self, value: Any) -> None:
        self.is_valid(value)

    def set_attributes(self, attributes: dict | None = None) -> None:
        self.attributes.clear()
        self.attributes_map.clear()
        for name in attributes or {}:
            key = name.strip().lower()
            self.attributes[name] = attributes[name]  # type: ignore[index]
            self.attributes_map[key] = name
