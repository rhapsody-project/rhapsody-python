import xml.etree.ElementTree as ElementTree
from datetime import datetime

import arrow
import pytest

from ..converter import (
    BooleanConverter,
    ConverterFactory,
    DateTimeConverter,
    NoneConverter,
    NumericConverter,
    StringConverter,
    TimestampConverter,
    TypeConverter,
)


@pytest.mark.parametrize(
    "converter_name, expected_type",
    [
        ("bool", BooleanConverter),
        ("boolean", BooleanConverter),
        ("date", DateTimeConverter),
        ("datetime", DateTimeConverter),
        ("double", NumericConverter),
        ("float", NumericConverter),
        ("int", NumericConverter),
        ("integer", NumericConverter),
        ("none", NoneConverter),
        ("null", NoneConverter),
        ("string", StringConverter),
        ("text", StringConverter),
        ("timestamp", TimestampConverter),
    ],
)
def test_converter_factory_get_converter(converter_name, expected_type):
    factory = ConverterFactory()
    actual = factory.get_converter(converter_name)
    assert type(actual) == expected_type


def test_converter_factory_get_converter_raises_error_for_unknown_converter():
    factory = ConverterFactory()
    with pytest.raises(IndexError):
        factory.get_converter("foo")


def test_converter_factory_get_instance():
    actual = ConverterFactory.get_instance()
    assert type(actual) == ConverterFactory
    assert ConverterFactory._instance == actual


@pytest.mark.parametrize(
    "value, expected",
    [
        (1, "int"),
        ("1", "int"),
        (1.1, "float"),
        ("1.1", "float"),
        (True, "bool"),
        ("true", "bool"),
        ("yes", "bool"),
        (False, "bool"),
        ("false", "bool"),
        ("no", "bool"),
        ("hello", "string"),
        (None, "none"),
    ],
)
def test_converter_factory_guess_type(value, expected):
    factory = ConverterFactory()
    assert factory.guess_type(value) == expected


def test_converter_factory_register_converter():
    """ """

    class TestConverter(TypeConverter):
        pass

    ConverterFactory.register_converter("test", type(TestConverter))
    converter_factory = ConverterFactory.get_instance()
    assert converter_factory.has_converter("test") == True


@pytest.mark.parametrize(
    "value, expected",
    [
        (True, True),
        ("true", True),
        ("True", True),
        ("TRUE", True),
        ("yes", True),
        ("Yes", True),
        ("YES", True),
        # False conditions
        (False, False),
        ("false", False),
        ("False", False),
        ("FALSE", False),
        ("no", False),
        ("No", False),
        ("NO", False),
        # Invalid conditions, yield False
        ("!true", False),
        ("invalid", False),
        ("nein", False),
        ("unknown", False),
    ],
)
def test_boolean_converter(value, expected):
    converter = BooleanConverter()
    assert converter.convert(value) == expected


@pytest.mark.parametrize(
    "value, date_string, date_format",
    [
        (-991958400, "1938-07-27T00:00:00+00:00", None),
        (1507627800, "2017-10-10T09:30:00+00:00", None),
        ("1938-07-27T00:00:00+00:00", "1938-07-27T00:00:00+00:00", None),
        ("2017-10-10T09:30:00+00:00", "2017-10-10T09:30:00+00:00", None),
        ("2017-10-10 09:30", "2017-10-10T09:30:00+00:00", None),
        ("2017-10-10 09:30", "2017-10-10T09:30:00+00:00", "YYYY-MM-DD HH:mm"),
    ],
)
def test_date_convert(value, date_string, date_format):
    converter = DateTimeConverter()

    attributes = dict()
    if date_format:
        attributes["format"] = date_format
    expected = arrow.get(date_string).datetime
    assert converter.convert(value, attributes=attributes) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        (-991958400, -991958400),
        (1507627800, 1507627800),
        ("1938-07-27T00:00:00+00:00", -991958400),
        ("2017-10-10T09:30:00+00:00", 1507627800),
    ],
)
def test_timestamp_convert(value, expected):
    converter = TimestampConverter()
    assert converter.convert(value) == expected


@pytest.mark.parametrize(
    "value, expected", [("", None), ("abc", None), (1, None), (None, None)]
)
def test_none_converter(value, expected):
    converter = NoneConverter()
    assert converter.convert(value) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        ("1", 1),
        ("1.5", 1.5),
        ("-20", -20),
    ],
)
def test_numeric_converter(value, expected):
    converter = NumericConverter()
    assert converter.convert(value) == expected


@pytest.mark.parametrize("value", ["nan", "inf", "-inf", "this is not a number"])
def test_numeric_converter_raises_error(value):
    converter = NumericConverter()
    with pytest.raises(ValueError):
        converter.convert(value)


@pytest.mark.parametrize(
    "value, expected",
    [("hello", "hello"), ("hello ", "hello"), (" hello world ", "hello world")],
)
def test_string_converter(value, expected):
    converter = StringConverter()
    assert converter.convert(value) == expected


def test_string_converter_with_cdata():
    xml = ElementTree.fromstring("<test><![CDATA[hello world]]></test>")
    converter = StringConverter()
    assert converter.convert(xml) == "hello world"
