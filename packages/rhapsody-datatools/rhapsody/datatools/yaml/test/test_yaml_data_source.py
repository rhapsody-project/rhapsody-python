import os

import pytest
from rhapsody.datatools.test.mocks import MockPerson

from ...models import ObjectDefinition
from ...populator import InMemoryPopulator, NoopPopulator
from ...util import fqcn
from ..data_source import YamlDataSource

TEST_DATA_FILE = "test/yaml/test.yaml"
TEST_COLLISION_DATA_FILE = "test/yaml/test-collision.yaml"
TEST_QUERY_DATA_FILE = "test/yaml/test-query.yaml"
TEST_REF_DATA_FILE = "test/yaml/test-ref.yaml"
TEST_SHORTHAND_DATA_FILE = "test/yaml/test-shorthand.yaml"
TEST_CONCISE_DATA_FILE = "test/yaml/test-concise.yaml"
TEST_RUNTIME_RESOLUTION_DATA_FILE = "test/yaml/test-runtime-resolution.yaml"


@pytest.fixture
def inmemory_populator() -> InMemoryPopulator:
    return InMemoryPopulator()


@pytest.fixture
def noop_populator() -> NoopPopulator:
    return NoopPopulator()


@pytest.fixture
def data_source(noop_populator: NoopPopulator) -> YamlDataSource:
    file_resource = get_resource(TEST_DATA_FILE)
    data_source = YamlDataSource(file=file_resource)
    data_source.populator = noop_populator
    return data_source


def get_resource(file: str) -> str:
    """Returns the path to the resource file."""
    resources_dir = os.path.abspath(os.path.dirname(__file__) + "/../../resources")
    return os.path.realpath(os.path.join(resources_dir, file))


def test_new_yaml_data_source() -> None:
    resource = get_resource(TEST_DATA_FILE)
    data_source = YamlDataSource(file=resource)

    assert data_source is not None
    assert data_source.populator is None
    assert data_source.file == resource


def test_prepare(data_source: YamlDataSource) -> None:
    data_source.prepare()

    assert data_source.data is not None
    assert data_source.is_prepared is True
    assert len(data_source.known_object_ids) == 2
    assert data_source.contains("mockperson-1") is True
    assert data_source.contains("mockperson-2") is True


def test_prepare_duplicate_ids() -> None:
    resource = get_resource(TEST_COLLISION_DATA_FILE)
    data_source = YamlDataSource(file=resource)
    data_source.populator = NoopPopulator()

    with pytest.raises(RuntimeError, match="Duplicate objects detected"):
        data_source.prepare()


def test_find_object(data_source: YamlDataSource) -> None:
    person_class = fqcn(MockPerson)
    data = {
        "objects": [
            {
                "id": "john-smith",
                "class": person_class,
                "properties": [
                    {"name": "name", "value": "John Smith"},
                ],
            },
        ]
    }

    data_source.data = data

    actual = data_source.find_object("john-smith")
    assert actual is not None
    assert isinstance(actual, ObjectDefinition) is True
    assert actual.get_property("name").value == "John Smith"


def test_process(
    data_source: YamlDataSource, inmemory_populator: InMemoryPopulator
) -> None:
    data_source.populator = inmemory_populator
    data_source.process()

    # Verify that the in memory populator is in an expected state:
    #   1. We should have persisted two objects.
    #   2. Those same two objects should be in the cache.
    #   3. The queue should be empty.
    assert len(inmemory_populator.memory_store) == 2
    assert len(inmemory_populator.queue) == 0
    assert len(inmemory_populator.cache) == 2

    # Assert against "mockperson-1"
    object_id = "mockperson-1"
    assert data_source.is_cached(object_id) is True

    actual = inmemory_populator.persisted_pairs[object_id]
    cached = inmemory_populator.cache.get("mockperson-1")
    assert isinstance(actual[1], MockPerson) is True
    assert actual[1].name == "John Smith"
    assert actual[1].address.address1 == "77 Massachusetts Ave."
    assert actual[1] == cached
    assert actual[1] == inmemory_populator.memory_store[actual[0].persisted_id]

    # Assert against "mockperson-2"
    object_id = "mockperson-2"
    assert data_source.is_cached(object_id) is True

    actual = inmemory_populator.persisted_pairs[object_id]
    cached = inmemory_populator.cache.get(object_id)
    assert isinstance(actual[1], MockPerson) is True
    assert actual[1].name == "Jane Smith"
    assert actual[1].address.address1 == "Massachusetts Hall"
    assert actual[1] == cached
    assert actual[1] == inmemory_populator.memory_store[actual[0].persisted_id]


def test_repr(data_source: YamlDataSource) -> None:
    result = repr(data_source)
    assert "YamlDataSource" in result
    assert "test.yaml" in result


def test_process_shorthand_syntax(inmemory_populator: InMemoryPopulator) -> None:
    """End-to-end test: a YAML file using compact/shorthand property syntax
    produces the same result as the equivalent verbose syntax."""
    resource = get_resource(TEST_SHORTHAND_DATA_FILE)
    data_source = YamlDataSource(file=resource)
    data_source.populator = inmemory_populator
    data_source.process()

    assert len(inmemory_populator.memory_store) == 2
    assert len(inmemory_populator.queue) == 0
    assert len(inmemory_populator.cache) == 2

    # mockperson-1 with nested address using shorthand properties
    object_id = "mockperson-1"
    actual = inmemory_populator.persisted_pairs[object_id]
    assert isinstance(actual[1], MockPerson)
    assert actual[1].name == "John Smith"
    assert actual[1].address.address1 == "77 Massachusetts Ave."  # type: ignore[attr-defined]
    assert actual[1].address.city == "Cambridge"  # type: ignore[attr-defined]
    assert actual[1].address.state == "MA"  # type: ignore[attr-defined]

    # mockperson-2
    object_id = "mockperson-2"
    actual = inmemory_populator.persisted_pairs[object_id]
    assert isinstance(actual[1], MockPerson)
    assert actual[1].name == "Jane Smith"
    assert actual[1].address.address1 == "Massachusetts Hall"  # type: ignore[attr-defined]
    assert actual[1].address.city == "Cambridge"  # type: ignore[attr-defined]


def test_process_concise_syntax(inmemory_populator: InMemoryPopulator) -> None:
    """End-to-end test: YAML native mapping/list conventions normalize and resolve."""
    resource = get_resource(TEST_CONCISE_DATA_FILE)
    data_source = YamlDataSource(file=resource)
    data_source.populator = inmemory_populator
    data_source.process()

    assert len(inmemory_populator.memory_store) == 2
    assert len(inmemory_populator.queue) == 0
    assert len(inmemory_populator.cache) == 2

    actual = inmemory_populator.persisted_pairs["mockperson-compact-1"]
    assert isinstance(actual[1], MockPerson)
    assert actual[1].name == "John Smith"
    assert actual[1].address.address1 == "77 Massachusetts Ave."  # type: ignore[attr-defined]
    assert actual[1].address.city == "Cambridge"  # type: ignore[attr-defined]
    assert actual[1].address.state == "MA"  # type: ignore[attr-defined]

    actual = inmemory_populator.persisted_pairs["mockperson-compact-2"]
    assert isinstance(actual[1], MockPerson)
    assert actual[1].name == "Jane Smith"
    assert actual[1].address.address1 == "Massachusetts Hall"  # type: ignore[attr-defined]
    assert actual[1].address.city == "Cambridge"  # type: ignore[attr-defined]


def test_process_runtime_resolution_features(
    inmemory_populator: InMemoryPopulator,
) -> None:
    resource = get_resource(TEST_RUNTIME_RESOLUTION_DATA_FILE)
    data_source = YamlDataSource(file=resource)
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
