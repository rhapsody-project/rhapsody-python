from typing import Any

import pytest

from ..util import extract_object_properties, fqcn, is_numeric, strtotype


class SimpleClass:
    class EmbeddedClass:
        pass


def test_extract_object_properties() -> None:
    class ExtractionObject:
        def __init__(self, foo: Any) -> None:
            self.foo = foo

    obj = ExtractionObject(foo="bar")
    setattr(obj, "baz", 123)

    actual = extract_object_properties(obj)
    assert actual["foo"] == "bar"
    assert actual["baz"] == 123

    #: Validate that base object properties like __class__, __name__, etc. are
    #: not included in the returned properties. [SWQ]
    for ignored_object_property in dir(object):
        assert ignored_object_property not in actual.keys()


@pytest.mark.parametrize(
    "obj, expected",
    [
        (object, "object"),
        (SimpleClass, f"{__name__}.SimpleClass"),
        (SimpleClass.EmbeddedClass, f"{__name__}.SimpleClass.EmbeddedClass"),
    ],
)
def test_fqcn(obj: type, expected: str) -> None:
    assert fqcn(obj) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        (1, True),
        ("1", True),
        (1.5, True),
        ("1.5", True),
        (-20, True),
        ("-20", True),
        ("nan", True),
        ("inf", True),
        ("-inf", True),
        ("test", False),
    ],
)
def test_is_numeric(value: Any, expected: bool) -> None:
    assert is_numeric(value) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        (bool, bool),
        ("bool", bool),
        ("boolean", bool),
        ("double", float),
        (float, float),
        ("float", float),
        (int, int),
        ("int", int),
        ("integer", int),
        (None, None),
        (None, None),
        ("none", None),
        ("null", None),
        (str, str),
        ("string", str),
        ("text", str),
    ],
)
def test_strtotype(value: Any, expected: type | None) -> None:
    assert strtotype(value) == expected
