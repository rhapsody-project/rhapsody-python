import logging
import xml.etree.ElementTree as ElementTree
from typing import Any

import pytest

from ..parser import PropertyParser

logger = logging.getLogger()


@pytest.mark.parametrize(
    "xml, attrs, attrs_map",
    [
        ("<property />", dict(), dict()),
        ("<property></property>", dict(), dict()),
        (
            '<property name="bar" value="puyo"/>',
            dict(name="bar", value="puyo"),
            dict(name="name", value="value"),
        ),
        (
            '<property Name="bar" VALUE="puyo"/>',
            dict(Name="bar", VALUE="puyo"),
            dict(name="Name", value="VALUE"),
        ),
    ],
)
def test_parse_attributes(
    xml: str, attrs: dict[str, str], attrs_map: dict[str, str]
) -> None:
    parser = PropertyParser()

    element = ElementTree.fromstring(xml)
    parser.parse_attributes(element)

    assert parser.attributes == attrs
    assert parser.attributes_map == attrs_map


@pytest.mark.parametrize(
    "xml, expected",
    [
        ('<property name="myprop"/>', ("myprop", None, None, None, None)),
        ('<property name="myprop"></property>', ("myprop", None, None, None, None)),
        ('<property name="myprop" value="foo"/>', ("myprop", str, "foo", None, None)),
        (
            '<property name="myprop" value="123" type="int"/>',
            ("myprop", int, 123, None, None),
        ),
        (
            '<property name="myprop" ref="some-other-object" />',
            ("myprop", None, None, "some-other-object", None),
        ),
        (
            '<property name="myprop" query="./some/xpath/query[0]" />',
            ("myprop", None, None, None, "./some/xpath/query[0]"),
        ),
    ],
)
def test_parse(xml: str, expected: tuple[Any, ...]) -> None:
    parser = PropertyParser()

    element = ElementTree.fromstring(xml)
    actual = parser.parse(element)
    assert actual.name == expected[0]
    assert actual.prop_type == expected[1]
    assert actual.value == expected[2]
    assert actual.ref == expected[3]
    assert actual.query == expected[4]
