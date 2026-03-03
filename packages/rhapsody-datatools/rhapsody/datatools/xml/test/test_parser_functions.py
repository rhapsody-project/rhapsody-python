import xml.etree.ElementTree as ElementTree

import pytest

from ...models import ObjectDefinition, Property
from ...test.mocks import MockAddress, MockPerson
from ...util import fqcn
from ..parser import parse_array, parse_map, parse_object, parse_value


def test_parse_array():
    xml = """
<array>
    <value>1</value>
    <value>2</value>
    <value>3</value>
    <value>4</value>
    <value>5</value>
</array>
"""
    element = ElementTree.fromstring(xml.strip())

    actual = parse_array(element)
    assert actual is not None
    assert len(actual) == 5


def test_parse_map():
    xml = """
<map>
    <value key="foo">bar</value>
    <value key="baz">123</value>
    <value key="quux">true</value>
</map>
"""
    element = ElementTree.fromstring(xml.strip())

    actual = parse_map(element)
    assert actual is not None
    assert len(actual) == 3
    assert actual["foo"] == "bar"
    assert actual["baz"] == 123
    assert actual["quux"] == True


def test_parse_map_raises_error_if_key_is_missing_on_value():
    xml = """
<map>
    <value>bar</value>
    <value key="baz">123</value>
    <value key="quux">true</value>
</map>
"""
    element = ElementTree.fromstring(xml.strip())

    with pytest.raises(KeyError):
        parse_map(element)


def test_parse_object():
    class_name = fqcn(MockPerson)
    xml = f'<object class="{class_name}"><property name="name" value="John Smith" /></object>'
    element = ElementTree.fromstring(xml.strip())

    actual = parse_object(element)
    assert actual is not None
    assert actual.id is None
    assert actual.get_type() == MockPerson
    assert len(actual.get_properties()) == 1
    assert actual.get_property("name").value == "John Smith"


def test_parse_complex_object():
    person_class = fqcn(MockPerson)
    address_class = fqcn(MockAddress)
    xml = f"""
<object id="mockperson-1" class="{person_class}">
    <property name="name" value="John Smith" />
    <property name="address">
        <object class="{address_class}">
            <property name="address1" value="77 Massachusetts Ave." />
            <property name="city" value="Cambridge" />
            <property name="state" value="MA" />
            <property name="zipCode" value="02139" type="string" />
        </object>
    </property>
</object>
"""
    element = ElementTree.fromstring(xml.strip())

    person = parse_object(element)
    assert person is not None
    assert person.id == "mockperson-1"
    assert len(person.properties) == 2
    assert person.get_property("name").value == "John Smith"
    assert isinstance(person.get_property("address").value, ObjectDefinition) == True

    address = person.get_property("address").value
    assert len(address.properties) == 4
    assert address.get_property("address1").value == "77 Massachusetts Ave."
    assert address.get_property("city").value == "Cambridge"
    assert address.get_property("state").value == "MA"
    assert address.get_property("zipCode").value == "02139"


# def test_ParseObject():
#     $file = get_resource(TEST_DATA_FILE)
#     $dataSource = new XmlDataSource($file, $this->getPopulator());

#     // ** Assert type derivation for object...
#     $xml = <<<EOT
# <object class="Rhapsody/SetupBundle/Test/Mocks/MockPerson">
# <property name="name" value="John Smith" />
# <property name="address">
#     <object class="Rhapsody/SetupBundle/Test/Mocks/MockAddress">
#         <property name="address1" value="1 Main St." />
#         <property name="city" value="Boston" />
#         <property name="state" value="MA" />
#     </object>
# </property>
# </object>
# EOT;
#     $element = new XmlElement($xml);
#     $ObjectDefinition = data_source.parseObject($element)
#     assert NotNull($ObjectDefinition);

#     $object = $ObjectDefinition->getInstance();
#     assert NotNull($object);
#     assert Equals('Rhapsody\SetupBundle\Test\Mocks\MockPerson', get_class($object));
#     assert Equals('John Smith', $object->getName());
#     assert NotNull($object->getAddress());
#     assert Equals('1 Main St.', $object->getAddress()->getAddress1());
#     assert Equals('Boston', $object->getAddress()->getCity());
#     assert Equals('MA', $object->getAddress()->getState());


def test_parse_value_for_array():
    xml = '<property name="test"><array><value>1</value><value>2</value></array></property>'
    element = ElementTree.fromstring(xml)

    #: Sanity check assertions:
    assert (
        list(element)[0] is not None
    ), "Expected property element for array value test to have an <array> child element."
    assert (
        list(element)[0].tag == "array"
    ), 'Expected array element to have the tag: "array".'

    #: Get the value using the data source.
    actual = parse_value(element)
    expected = [1, 2]
    assert actual == expected


def test_parse_value_for_empty_array():

    xml = '<property name="test"><array></array></property>'
    element = ElementTree.fromstring(xml)

    #: Sanity check assertions:
    assert (
        list(element)[0] is not None
    ), "Expected property element for array value test to have an <array> child element."
    assert (
        list(element)[0].tag == "array"
    ), 'Expected array element to have the tag: "array".'

    #: Get the value using the data source.
    actual = parse_value(element)
    expected = []
    assert actual == expected


def test_parse_value_for_object():
    class_name = fqcn(MockPerson)
    xml = f'<property name="test"><object class="{class_name}"><property name="name" value="John Smith" /></object></property>'
    element = ElementTree.fromstring(xml.strip())

    actual = parse_value(element)
    assert actual is not None
    assert isinstance(actual, ObjectDefinition)
    assert actual.get_type() == MockPerson
    assert actual.get_property("name").value == "John Smith"


@pytest.mark.parametrize(
    "xml, expected_value, expected_type",
    [
        ('<property name="test" value="1" />', 1, int),
        ('<property name="test" value="1.1" />', 1.1, float),
        ('<property name="test" value="true" />', True, bool),
        ('<property name="test" value="hello" />', "hello", str),
        ('<property name="test" value="012345" type="string" />', "012345", str),
        ('<property name="test" />', None, type(None)),
    ],
)
def test_parse_value_for_scalars(xml, expected_value, expected_type):
    element = ElementTree.fromstring(xml)

    actual = parse_value(element)
    assert actual == expected_value
    assert type(actual) == expected_type
