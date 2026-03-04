from typing import Any

import pytest

from ..parser import BaseParser


def test_instantiate() -> None:
    actual = BaseParser()

    assert actual.attributes == dict()
    assert actual.attributes_map == dict()
    assert actual._log is None


def test_parser_attributes_set_correctly() -> None:
    parser = BaseParser()

    attributes = dict(Foo=1, bar="baz")
    parser.set_attributes(attributes)

    expected = attributes["Foo"]
    assert "foo" in parser.attributes_map
    assert parser.get_attribute("Foo") == expected
    assert parser.get_attribute("foo") == expected

    expected = attributes["bar"]
    assert "bar" in parser.attributes_map
    assert parser.get_attribute("bar") == expected


@pytest.mark.parametrize(
    "key, attr_value, bool_value",
    [
        ("foo", True, True),
        ("foo", "True", True),
        ("foo", "Yes", True),
        ("bar", False, False),
        ("bar", "Falase", False),
        ("bar", "No", False),
    ],
)
def test_parser_handling_of_boolean_attributes(
    key: str, attr_value: Any, bool_value: bool
) -> None:
    parser = BaseParser()
    parser.set_attributes({key: attr_value})

    assert parser.has_attribute(key) == True
    assert parser.get_attribute(key) == attr_value
    assert parser.get_boolean_attribute(key) == bool_value
