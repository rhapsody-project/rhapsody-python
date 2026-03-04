from typing import Any

import pytest

from ..data_source import DataSource
from ..models import Field, ObjectDefinition, Property, Query
from ..populator import NoopPopulator


class SimpleObject:
    def __init__(self) -> None:
        self.foo = None
        self.baz = None
        self.quux = None


class StrictObject:
    __slots__ = ("name",)

    def __init__(self) -> None:
        self.name = None


@pytest.fixture
def noop_populator() -> NoopPopulator:
    return NoopPopulator()


@pytest.fixture
def mock_populator_lookup(mocker: Any, noop_populator: NoopPopulator) -> Any:
    _mock = mocker.patch.object(noop_populator, "lookup")
    return _mock


@pytest.fixture
def mock_populator_query(mocker: Any, noop_populator: NoopPopulator) -> Any:
    _mock = mocker.patch.object(noop_populator, "query")
    return _mock


@pytest.fixture
def data_source(noop_populator: NoopPopulator) -> DataSource:
    data_source = DataSource()
    data_source.populator = noop_populator
    return data_source


@pytest.fixture
def referenced_object() -> ObjectDefinition:
    object_definition = ObjectDefinition(id="reference-object", obj_type=SimpleObject)
    object_definition.add_property(Property(name="foo", value="bar"))
    object_definition.add_property(Property(name="baz", value=123))
    object_definition.add_property(Property(name="quux", value=dict()))
    return object_definition


def test_new_data_source() -> None:
    data_source = DataSource()

    assert data_source.populator == None
    assert data_source.is_prepared == False


def test_caching(data_source: DataSource) -> None:
    key = "test"
    expected = object()

    data_source.cache(key, expected)
    assert data_source.is_cached(key) == True
    assert data_source.get(key) == expected


def test_caching_raises_error_for_object_definition(data_source: DataSource) -> None:
    with pytest.raises(TypeError):
        data_source.cache("test", ObjectDefinition())


def test_find_object_raises_runtime_error_for_base_data_source(
    data_source: DataSource,
) -> None:
    with pytest.raises(RuntimeError):
        data_source.find_object("any-id")


def test_handle_raises_runtime_error_for_base_data_source(
    data_source: DataSource,
) -> None:
    with pytest.raises(RuntimeError):
        data_source.handle()


def test_queue(data_source: DataSource) -> None:
    obj = ObjectDefinition(id="test-object")
    instance = object()

    data_source.queue(obj, instance)
    assert len(data_source.populator.queue) == 1
    assert data_source.populator.queue[0] == (obj, instance)


def test_get_object_definition_reference_from_populator_lookup(
    data_source: DataSource, mock_populator_lookup: Any
) -> None:
    obj = ObjectDefinition(id="test-object")
    mock_populator_lookup.return_value = obj

    actual = data_source.get_object_definition_reference(obj.id)
    mock_populator_lookup.assert_called_once_with(obj.id)
    assert actual == obj


def test_get_object_definition_reference_raises_type_error_when_object_with_id_not_found(
    data_source: DataSource,
) -> None:
    obj = ObjectDefinition(id="test-object")
    with pytest.raises(TypeError):
        data_source.get_object_definition_reference(obj.id)


def test_prepare(data_source: DataSource) -> None:
    data_source.prepare()
    assert data_source.is_prepared == True


def test_resolve_object_definition(data_source: DataSource) -> None:
    obj = ObjectDefinition(id="test-object", obj_type=SimpleObject)
    obj.add_property(Property(name="foo", value="bar"))
    obj.add_property(Property(name="baz", value=123))
    obj.add_property(Property(name="quux", value=dict()))

    actual = data_source.resolve_object_definition(obj)
    assert isinstance(actual, SimpleObject)
    assert actual.foo == "bar"
    assert actual.baz == 123
    assert actual.quux == dict()


def test_resolve_object_definition_for_cached_object(data_source: DataSource) -> None:
    cached_obj = object()
    data_source.cache("cached-object", cached_obj)

    obj = ObjectDefinition(id="cached-object", obj_type=SimpleObject)
    actual = data_source.resolve_object_definition(obj)
    assert actual == cached_obj


def test_resolve_object_definition_for_reference_definition(
    mocker: Any, data_source: DataSource, referenced_object: ObjectDefinition
) -> None:
    referenced_instance = object()

    #: Why are we adding the instance of the referenced object to the cache as
    #: well as mocking out the ``get_object_definition_reference`` method?
    #:
    #: This ensures that two (2) things happen:
    #:
    #:   1. When ``get_object_definition_reference`` is called, it will return
    #:      an ``ObjectDefinition``. This is a control. It ensures that we're
    #:      testing for the cases where an ObjectDefinition is always returned
    #:      from the call to this method to test the branch of logic we're
    #:      interested in testing.
    #:
    #:   2. By adding the instance of the reference to the cache, we short
    #:      circuit the rest of the function, without complicating the test
    #:      case further by testing other functionality which is discretely
    #:      tested elsewhere.
    #:
    data_source.cache(referenced_object.id, referenced_instance)  # type: ignore[arg-type]
    mocker.patch.object(
        data_source, "get_object_definition_reference", return_value=referenced_object
    )

    ref_obj = ObjectDefinition(id="test-object", ref=referenced_object.id)
    actual = data_source.resolve_object_definition(ref_obj)
    assert actual == referenced_instance


def test_resolve_object_definition_for_nontyped_abstract_definition(
    data_source: DataSource,
) -> None:
    abstract_obj = ObjectDefinition(id="test-object", obj_type=None, is_abstract=True)
    abstract_obj.add_property(Property(name="piyo", value="puyo"))

    actual = data_source.resolve_object_definition(abstract_obj)
    assert isinstance(actual, object)
    assert getattr(actual, "piyo") == "puyo"


def test_resolve_object_definition_for_nontyped_concrete_definition(
    data_source: DataSource,
) -> None:
    bad_obj = ObjectDefinition(id="test-object", obj_type=None, is_abstract=False)
    with pytest.raises(TypeError):
        data_source.resolve_object_definition(bad_obj)


def test_resolve_object_definition_with_parent(
    mocker: Any, data_source: DataSource, referenced_object: ObjectDefinition
) -> None:
    mocker.patch.object(
        data_source, "get_object_definition_reference", return_value=referenced_object
    )

    parent_ref = referenced_object.id
    child = ObjectDefinition(
        id="child-object", obj_type=SimpleObject, parent_ref=parent_ref
    )
    child.add_property(Property(name="baz", value=789))
    child.add_property(Property(name="quux", value=list()))

    actual = data_source.resolve_object_definition(child)
    assert isinstance(actual, SimpleObject)
    assert actual.foo == "bar"
    assert actual.baz == 789
    assert actual.quux == list()


@pytest.mark.parametrize(
    "expected_value",
    [
        "foo",
        123,
    ],
)
def test_resolve_property_value(
    expected_value: object, data_source: DataSource
) -> None:
    property = Property(name="test-property", value=expected_value)

    actual = data_source.resolve_property_value(property)
    assert actual == expected_value


def test_resolve_property_value_for_object_definition(
    data_source: DataSource, referenced_object: ObjectDefinition
) -> None:
    property = Property(name="test-property", value=referenced_object)
    actual = data_source.resolve_property_value(property)
    assert actual is not None
    assert actual.foo == "bar"
    assert actual.baz == 123
    assert actual.quux == dict()


def test_resolve_property_value_for_reference(
    mocker: Any, data_source: DataSource, referenced_object: ObjectDefinition
) -> None:
    mocker.patch.object(
        data_source, "get_object_definition_reference", return_value=referenced_object
    )

    property = Property(name="test-property", ref=referenced_object.id)
    actual = data_source.resolve_property_value(property)
    assert actual is not None
    assert actual.foo == "bar"
    assert actual.baz == 123
    assert actual.quux == dict()


def test_resolve_property_value_for_query(mocker: Any, data_source: DataSource) -> None:
    expected = SimpleObject()
    mocker.patch.object(data_source.populator, "query", return_value=expected)

    query = Query(
        name="test-query", statement="SELECT * FROM test", result_type=SimpleObject
    )
    property = Property(name="test-property", value=query)

    actual = data_source.resolve_property_value(property)
    assert actual is not None
    assert actual == expected


def test_resolve_property_value_for_property_query_string(
    mocker: Any, data_source: DataSource
) -> None:
    expected = SimpleObject()
    expected.foo = "captain"  # type: ignore[assignment]
    mocker.patch.object(data_source.populator, "query", return_value=expected)

    property = Property(
        name="owner",
        query="owner-query",
        prop_type=SimpleObject,
    )

    actual = data_source.resolve_property_value(property)
    assert actual == expected


def test_resolve_property_value_for_field_accessor_on_reference(
    mocker: Any, data_source: DataSource, referenced_object: ObjectDefinition
) -> None:
    mocker.patch.object(
        data_source, "get_object_definition_reference", return_value=referenced_object
    )

    property = Property(
        name="owner_name",
        ref=referenced_object.id,
        field=Field("foo"),
    )

    actual = data_source.resolve_property_value(property)
    assert actual == "bar"


def test_resolve_property_value_recursively_resolves_container_values(
    data_source: DataSource, referenced_object: ObjectDefinition
) -> None:
    property = Property(
        name="payload",
        value={
            "lead": referenced_object,
            "members": [referenced_object],
        },
    )

    actual = data_source.resolve_property_value(property)
    assert isinstance(actual["lead"], SimpleObject)
    assert isinstance(actual["members"][0], SimpleObject)
    assert actual["lead"].foo == "bar"
    assert actual["members"][0].foo == "bar"


def test_resolve_property_values(
    data_source: DataSource, referenced_object: ObjectDefinition
) -> None:
    actual = data_source.resolve_property_values(referenced_object)
    assert actual is not None
    assert len(actual) == 3
    assert actual["foo"] == "bar"
    assert actual["baz"] == 123
    assert actual["quux"] == dict()


def test_resolve_property_values_wraps_resolution_errors_with_context(
    data_source: DataSource,
) -> None:
    obj = ObjectDefinition(id="test-object", obj_type=SimpleObject)
    obj.add_property(Property(name="owner", ref="missing-reference"))

    with pytest.raises(RuntimeError, match="Failed to resolve property value"):
        data_source.resolve_object_definition(obj)


def test_resolve_object_definition_wraps_apply_errors_with_context(
    data_source: DataSource,
) -> None:
    obj = ObjectDefinition(id="strict-object", obj_type=StrictObject)
    obj.add_property(Property(name="address", value="missing-slot"))

    with pytest.raises(RuntimeError, match="Failed to apply resolved property"):
        data_source.resolve_object_definition(obj)


def test_resolve_query(mocker: Any, data_source: DataSource) -> None:
    expected = SimpleObject()
    mock_populator_query = mocker.patch.object(
        data_source.populator, "query", return_value=expected
    )

    query = Query(
        name="test-query",
        statement="SELECT * FROM test_objects WHERE foo.id = 1",
        result_type=SimpleObject,
    )
    actual = data_source.resolve_query(query)

    assert actual is not None
    assert actual == expected
    assert data_source.is_cached(query.name)
    mock_populator_query.assert_called_once_with(query)


def test_resolve_query_raises_error_if_none_is_returned(
    data_source: DataSource, mock_populator_query: Any
) -> None:
    mock_populator_query.return_value = None
    query = Query(
        name="test-query",
        statement="SELECT * FROM test_objects WHERE foo.id = 1",
        result_type=SimpleObject,
    )
    with pytest.raises(TypeError):
        data_source.resolve_query(query)
    mock_populator_query.assert_called_once_with(query)


def test_resolve_reference(mocker: Any, data_source: DataSource) -> None:
    obj = ObjectDefinition(id="test-object", obj_type=SimpleObject)
    obj.add_property(Property(name="foo", value="bar"))
    obj.add_property(Property(name="baz", value=123))
    obj.add_property(Property(name="quux", value=dict()))
    reference = "test-object"

    mocker.patch.object(
        data_source, "get_object_definition_reference", return_value=obj
    )

    actual = data_source.resolve_reference(reference)
    assert actual is not None
    assert isinstance(actual, SimpleObject)
    assert actual.foo == "bar"
    assert actual.baz == 123
    assert actual.quux == dict()
