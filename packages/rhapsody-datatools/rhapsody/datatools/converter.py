import logging
import math
from typing import Any, Union
from xml.etree.ElementTree import Element

import arrow

from .util import is_numeric

logger = logging.getLogger("rhapsody.datatools")


class TypeConverter:
    """A base class for all type converters."""

    def convert(self, value: Any, attributes: dict | None = None) -> Any:
        raise NotImplementedError(
            f"{type(self).__name__} must implement convert(value, attributes)."
        )


class BooleanConverter(TypeConverter):
    """ """

    def convert(self, value: Any, attributes: dict | None = None) -> bool:
        booleans = {"true": True, "yes": True, "false": False, "no": False}
        if isinstance(value, str):
            value = value.strip().lower()
            return booleans[value] if value in booleans else False
        return value if isinstance(value, bool) else False


class DateTimeConverter(TypeConverter):
    """A type converter that converts a value to a datetime.

    The ``DateTimeConverter`` can take a string-representation of a date and
    time and will return the ``datetime`` object representing it. It can also
    convert an integer timestamp to a ``datetime`` object.
    """

    def convert(self, value: Any, attributes: dict | None = None) -> Any:
        attributes = attributes or {}
        if is_numeric(value):
            dt = arrow.get(int(value))
            return dt.datetime

        dt_format = attributes["format"] if "format" in attributes else None
        if dt_format:
            return arrow.get(str(value), dt_format).datetime
        return arrow.get(str(value)).datetime


class NoneConverter(TypeConverter):
    """ """

    def convert(self, value: Any, attributes: dict | None = None) -> None:
        return None


class NumericConverter(TypeConverter):
    """ """

    def convert(self, value: Any, attributes: dict | None = None) -> Any:
        value = value.strip()
        numeric_value = float(value)
        if math.isnan(numeric_value) or math.isinf(numeric_value):
            raise ValueError(
                f"Cannot convert string: '{value}' to numeric. "
                "The values: NaN, Inf, -Inf are not supported."
            )

        if numeric_value.is_integer():
            return int(numeric_value)
        return numeric_value


class StringConverter(TypeConverter):
    """A value-converter that takes an input and returns a string."""

    def convert(self, value: Any, attributes: dict | None = None) -> str:
        """Convert ``value`` and return a string.

        :param value: The value to be converted.
        :param attributes: The list of attributes. Defaults to an empty list.
        :return: The value as a string.
        """
        if isinstance(value, Element):
            return str(value.text).strip()
        return str(value.strip())


class TimestampConverter(TypeConverter):
    """A type converter that converts a value to a timestamp.

    The ``TimestampConverter`` can take a string-representation of a date and
    return the integer timestamp for it. If the value to be converted is already
    an integer, the ``TimestampConverter`` will cast the value to an ``int`` and
    return it without further modification.
    """

    def convert(self, value: Any, attributes: dict | None = None) -> Any:
        if is_numeric(value):
            return arrow.get(int(value)).int_timestamp
        return arrow.get(value).int_timestamp


class ConverterFactory:
    """ """

    #: Instance of the ``ConverterFactory``
    _instance: "ConverterFactory | None" = None

    #: An associative array that tracks an array of constructor arguments mapped
    #: to the converter's name.
    converter_args: dict[str, Any] = dict()

    #: Array of converters, mapped to their converter class.
    converters_map: dict[str, type] = dict(
        bool=BooleanConverter,
        boolean=BooleanConverter,
        date=DateTimeConverter,
        datetime=DateTimeConverter,
        double=NumericConverter,
        float=NumericConverter,
        int=NumericConverter,
        integer=NumericConverter,
        none=NoneConverter,
        null=NoneConverter,
        str=StringConverter,
        string=StringConverter,
        text=StringConverter,
        timestamp=TimestampConverter,
    )

    #: Array of instantiated converter classes.
    converters: list[TypeConverter] = list()

    def convert(
        self, value: Any, value_type: Any = None, attributes: dict | None = None
    ) -> Any:
        attributes = attributes or {}
        if not value_type:
            value_type = self.guess_type(value)
        converter = ConverterFactory.get_converter(value_type)
        return converter.convert(value, attributes)

    @classmethod
    def get_converter(cls, name: str) -> TypeConverter:
        """Get a converter by type.

        :param name: The name of the converter type to lookup.
        """
        if name not in cls.converters_map:
            raise IndexError(f"Invalid converter: {name}.")

        converter_type = cls.converters_map[name]
        converter_args = cls.converter_args.get(name, dict())
        return converter_type(**converter_args)  # type: ignore[no-any-return]

    def guess_type(self, value: Any) -> str:
        """ """
        booleans = ["true", "yes", "false", "no"]

        if value is not None:
            #: If the value is numeric, we can determine whether it is an integer, or a float...
            if is_numeric(value):
                return "int" if float(value).is_integer() else "float"

            #: A value is boolean if it satisfies the is_bool test, or the value is `true` or `false`
            if isinstance(value, bool) or value.lower() in booleans:
                return "bool"
            return "string"
        return "none"

    @classmethod
    def get_instance(cls) -> "ConverterFactory":
        if not cls._instance:
            cls._instance = ConverterFactory()
        return cls._instance

    @classmethod
    def has_converter(cls, name: str) -> bool:
        """Checks to see if support exists for a given converter, by name.

        :param name: The name of the converter
        :return: ``True`` if converter is supported; ``false`` otherwise.
        """
        return name in cls.converters_map

    @classmethod
    def register_converter(
        cls,
        name: str,
        converter_type: type,
        converter_args: Union[dict, list, None] = None,
    ) -> None:
        """Register a new converter in the map of converters.

        :param name: The name of the converter.
        :param converter_type: The type of of the converter.
        :param converter_args: The constructor args to pass into the converter.
        """
        cls.converters_map[name] = converter_type
        if converter_args:
            cls.converter_args[name] = converter_args
