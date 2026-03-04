import logging
import xml.etree.ElementTree as ElementTree

import pytest

from ...util import fqcn
from ..parser import ObjectDefinitionParser

logger = logging.getLogger()


class HelloWorldObject:
    def __init__(self) -> None:
        self.greeting = None
        self.subject = None


def test_is_valid() -> None:
    xml = '<object class="my.test.Clazz" />'
    element = ElementTree.fromstring(xml)

    parser = ObjectDefinitionParser()
    try:
        parser.is_valid(element)
    except:
        pytest.fail(f"Failed to validated XML: {element}")


def test_is_valid_parent_and_ref() -> None:
    xml = '<object parent="MyParent" ref="ThatOtherClass" />'
    element = ElementTree.fromstring(xml)
    parser = ObjectDefinitionParser()

    with pytest.raises(ValueError):
        parser.is_valid(element)


def test_is_valid_no_class_no_ref() -> None:
    xml = "<object />"
    element = ElementTree.fromstring(xml)
    parser = ObjectDefinitionParser()

    with pytest.raises(ValueError):
        parser.is_valid(element)


def test_is_valid_non_object_element() -> None:
    xml = "<notanobject />"
    element = ElementTree.fromstring(xml)
    parser = ObjectDefinitionParser()

    with pytest.raises(RuntimeError):
        parser.is_valid(element)


def test_is_valid_none() -> None:
    parser = ObjectDefinitionParser()

    with pytest.raises(TypeError):
        parser.is_valid(None)


def testget_boolean_attribute() -> None:
    parser = ObjectDefinitionParser()
    parser.set_attributes(dict(abstract="true"))

    actual = parser.get_boolean_attribute("abstract")
    assert len(parser.get_attributes()) == 1
    assert parser.get_attribute("abstract") == "true"
    assert actual is True


def test_parse() -> None:
    class_name = fqcn(HelloWorldObject)
    xml = f"""
<object id="myobj" class="{class_name}" transient="true">
    <property name="greeting" value="hello" />
    <property name="subject" value="world" />
</object>
"""

    parser = ObjectDefinitionParser()
    element = ElementTree.fromstring(xml.strip())

    actual = parser.parse(element)
    assert actual.id == "myobj"
    assert actual._type == HelloWorldObject
    assert actual.parent_ref is None
    assert actual.ref is None
    assert actual.is_abstract == False
    assert actual.is_transient == True
