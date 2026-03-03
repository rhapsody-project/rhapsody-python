import logging


class BaseParser:
    """The base parser that all other parsers inherit from."""

    def __init__(self):
        #: The array of parsed attributes.
        self.attributes = dict()

        #: An associative array of attribute case-insensitive key values to the
        #: name indices of the attributes stored in the <tt>attributes</tt> array.
        self.attributes_map = dict()

        self._log = None

    def is_valid(self, value):
        raise NotImplementedError(
            f"{type(self).__name__} must implement is_valid(value)."
        )

    def get_attribute(self, name: str, default=None):
        key = name.strip().lower()
        if key in self.attributes_map:
            attr_name = self.attributes_map[key]
            return self.attributes.get(attr_name)
        return default

    def get_attributes(self):
        return self.attributes

    def get_boolean_attribute(self, name):
        booleans = {"true": True, "yes": True, "false": False, "no": False}
        value = self.get_attribute(name)
        if isinstance(value, str):
            bool_value = value.strip().lower()
            if not isinstance(value, bool) and bool_value in booleans:
                return booleans[bool_value]
        return value if isinstance(value, bool) else False

    @property
    def log(self):
        if self._log is None:
            self._log = logging.Logger(type(self).__qualname__)
        return self._log

    def has_attribute(self, name) -> bool:
        key = name.strip().lower()
        return key in self.attributes_map

    def parse(self, value):
        self.is_valid(value)

    def set_attributes(self, attributes: dict | None = None):
        self.attributes.clear()
        self.attributes_map.clear()
        for name in attributes or {}:
            key = name.strip().lower()
            self.attributes[name] = attributes[name]
            self.attributes_map[key] = name
