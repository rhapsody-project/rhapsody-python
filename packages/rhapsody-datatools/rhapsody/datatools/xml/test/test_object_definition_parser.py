import logging
import pytest
import xml.etree.ElementTree as ElementTree
from ...util import fqcn
from ..parser import ObjectDefinitionParser

logger = logging.getLogger()


class HelloWorldObject():
    def __init__(self) -> None:
        self.greeting = None
        self.subject = None


def test_is_valid():
    xml = '<object class="my.test.Clazz" />'
    element = ElementTree.fromstring(xml)

    parser = ObjectDefinitionParser()
    try:
        parser.is_valid(element)
    except:
        pytest.fail(f"Failed to validated XML: {element}")


def test_is_valid_parent_and_ref():
    xml = '<object parent="MyParent" ref="ThatOtherClass" />'
    element = ElementTree.fromstring(xml)
    parser = ObjectDefinitionParser()

    with pytest.raises(ValueError):
        parser.is_valid(element)


def test_is_valid_no_class_no_ref():
    xml = '<object />'
    element = ElementTree.fromstring(xml)
    parser = ObjectDefinitionParser()

    with pytest.raises(ValueError):
        parser.is_valid(element)


def test_is_valid_non_object_element():
    xml = '<notanobject />'
    element = ElementTree.fromstring(xml)
    parser = ObjectDefinitionParser()

    with pytest.raises(RuntimeError):
        parser.is_valid(element)


def test_is_valid_none():
    parser = ObjectDefinitionParser()

    with pytest.raises(TypeError):
        parser.is_valid(None)


# def testApplyAttributes():
#     // NOTE: This XML is actually invalid, we're using it solely to make sure we're getting all possible attributes correctly!
#     xml = '<object abstract="true" class="My\Class\Object" id="myobj" parent="myparent" ref="myref" transient="true" />'

#     $metadata = new ObjectMetadata()
#     parser = ObjectDefinitionParser()
#     element = ElementTree.fromstring(xml)
#     parser.parseAttributes(element)

#     parser.applyAttributes($metadata)

#     assert Equals('My\Class\Object', $metadata->getClassName())
#     assert Equals('myobj', $metadata->getName())
#     assert Equals('myparent', $metadata->getParentRef())
#     assert Equals('myref', $metadata->getRef('ref'))
#     assert True($metadata->isAbstract())
#     assert True($metadata->isTransient())


# def testApplyAttributeAbstract():
#     // NOTE: This XML is actually invalid, we're using it solely to make sure we're getting all possible attributes correctly!
#     $xml = '<object abstract="true" />'

#     $metadata = new ObjectMetadata()
#     parser = ObjectDefinitionParser()
#     element = ElementTree.fromstring(xml)

#     parser.parseAttributes(element)
#     parser.applyAttributes($metadata)

#     assert Equals(1, count(parser.get_attributes()))
#     assert Equals('true', parser.get_attribute('abstract'))
#     assert True($metadata->isAbstract())


# def testGet_attributes():
#     // NOTE: This XML is actually invalid, we're using it solely to make sure we're getting all possible attributes correctly!
#     $xml = '<object abstract="true" class="My\Class\Object" id="myobj" parent="myparent" ref="myref" transient="true" />'

#     parser = ObjectDefinitionParser()
#     element = ElementTree.fromstring(xml)
#     parser.parseAttributes(element)

#     $attrs = parser.get_attributes()
#     assert Equals(6, count($attrs))
#     assert Equals('true', $attrs['abstract'])
#     assert Equals('My\Class\Object', $attrs['class'])
#     assert Equals('myobj', $attrs['name'])
#     assert Equals('myparent', $attrs['parent'])
#     assert Equals('myref', $attrs['ref'])
#     assert Equals('true', $attrs['transient'])


def testget_boolean_attribute():
    parser = ObjectDefinitionParser()
    parser.set_attributes(dict(abstract="true"))

    actual = parser.get_boolean_attribute('abstract')
    assert len(parser.get_attributes()) == 1
    assert parser.get_attribute('abstract') == "true"
    assert actual is True


def test_parse():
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
