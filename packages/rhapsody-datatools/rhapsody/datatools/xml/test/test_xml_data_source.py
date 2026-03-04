import os
import xml.etree.ElementTree as ElementTree

import pytest
from rhapsody.datatools.test.mocks import MockEmployee, MockPerson

from ...models import ObjectDefinition
from ...populator import InMemoryPopulator, NoopPopulator
from ...util import fqcn
from ..data_source import XmlDataSource

EMPTY_FILE = "test/empty"
TEST_COLLISION_DATA_FILE = "test/xml/test-collision.xml"
TEST_DATA_FILE = "test/xml/test.xml"
TEST_QUERY_DATA_FILE = "test/xml/test-query.xml"
TEST_REF_DATA_FILE = "test/xml/test-ref.xml"
TEST_RUNTIME_RESOLUTION_DATA_FILE = "test/xml/test-runtime-resolution.xml"


@pytest.fixture
def inmemory_populator() -> InMemoryPopulator:
    return InMemoryPopulator()


@pytest.fixture
def noop_populator() -> NoopPopulator:
    return NoopPopulator()


@pytest.fixture
def data_source(noop_populator: NoopPopulator) -> XmlDataSource:
    file_resource = get_resource(TEST_DATA_FILE)
    data_source = XmlDataSource(file=file_resource)
    data_source.populator = noop_populator
    return data_source


def get_resource(file: str) -> str:
    """Returns the path to  the resource file.

    :param file: The name of the file.
    :return: the real path of the resource.
    """
    resources_dir = os.path.abspath(os.path.dirname(__file__) + "/../../resources")
    return os.path.realpath(os.path.join(resources_dir, file))


def test_new_xml_data_source() -> None:
    resource = get_resource(TEST_DATA_FILE)
    data_source = XmlDataSource(file=resource)

    assert data_source is not None
    assert data_source.populator is None
    assert data_source.file == resource


def test_prepare(data_source: XmlDataSource) -> None:
    data_source.prepare()

    assert data_source.xml is not None
    assert data_source.is_prepared is True
    assert len(data_source.known_object_ids) == 4
    assert data_source.contains("mockperson-1") is True
    assert data_source.contains("mockperson-2") is True
    assert data_source.contains("john smith") is True
    assert data_source.contains("jane smith") is True


def test_find_object(data_source: XmlDataSource) -> None:
    person_class = fqcn(MockPerson)
    employee_class = fqcn(MockEmployee)
    xml = f"""
<?xml version="1.0" encoding="UTF-8"?>
<rhapsody:data xmlns:rhapsody="http://rhapsody-project.github.io/datafixtures">
<object id="john-smith" class="{person_class}">
    <property name="name" value="John Smith" />
</object>
<object class="{employee_class}">
    <property name="person" ref="john-smith" />
</object>
</rhapsody:data>
"""

    file_resource = get_resource(EMPTY_FILE)
    data_source.file = file_resource
    data_source.xml = ElementTree.fromstring(str(xml).strip())

    actual = data_source.find_object("john-smith")
    assert actual is not None
    assert isinstance(actual, ObjectDefinition) == True
    assert actual.get_property("name").value == "John Smith"


def test_process(
    data_source: XmlDataSource, inmemory_populator: InMemoryPopulator
) -> None:
    data_source.populator = inmemory_populator
    data_source.process()

    #: Verify that the in memory populator is in an expected state, that is:
    #:
    #:   1. We should have persisted two objects.
    #:   2. Those same two objects should be in the cache.
    #:   3. The queue should be empty.
    assert len(inmemory_populator.memory_store) == 2
    assert len(inmemory_populator.queue) == 0
    # 4 cache entries: 2 by id + 2 by name
    assert len(inmemory_populator.cache) == 4

    #: Assert against "mockperson-1"
    object_id = "mockperson-1"
    assert data_source.is_cached(object_id) == True

    actual = inmemory_populator.persisted_pairs[object_id]
    cached = inmemory_populator.cache.get("mockperson-1")
    assert isinstance(actual[1], MockPerson) == True
    assert actual[1].name == "John Smith"
    assert actual[1].address.address1 == "77 Massachusetts Ave."
    assert actual[1] == cached
    assert actual[1] == inmemory_populator.memory_store[actual[0].persisted_id]

    #: Assert against "mockperson-2"
    object_id = "mockperson-2"
    assert data_source.is_cached(object_id) == True

    actual = inmemory_populator.persisted_pairs[object_id]
    cached = inmemory_populator.cache.get(object_id)
    assert isinstance(actual[1], MockPerson) == True
    assert actual[1].name == "Jane Smith"
    assert actual[1].address.address1 == "Massachusetts Hall"
    assert actual[1] == cached
    assert actual[1] == inmemory_populator.memory_store[actual[0].persisted_id]


def test_process_runtime_resolution_features(
    inmemory_populator: InMemoryPopulator,
) -> None:
    resource = get_resource(TEST_RUNTIME_RESOLUTION_DATA_FILE)
    data_source = XmlDataSource(file=resource)
    data_source.populator = inmemory_populator

    captain = MockPerson()
    captain.name = "Captain"  # type: ignore[assignment]
    inmemory_populator.queries["owner-query"] = captain

    data_source.process()

    actual = inmemory_populator.persisted_pairs["container-1"][1]
    assert actual.owner_from_query == captain
    assert actual.owner_name == "Alice"

    assert isinstance(actual.members, list)
    assert len(actual.members) == 2
    assert isinstance(actual.members[0], MockPerson)
    assert isinstance(actual.members[1], MockPerson)
    assert actual.members[0].name == "Alice"
    assert actual.members[1].name == "Bob"

    assert isinstance(actual.metadata["lead"], MockPerson)
    assert actual.metadata["lead"].name == "Alice"
    assert isinstance(actual.metadata["roster"], list)
    assert actual.metadata["roster"][0].name == "Alice"
    assert actual.metadata["roster"][1].name == "Bob"
