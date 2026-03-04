from typing import Any

import pytest

from ..data_source import InMemoryDataSource
from ..models import ObjectDefinition
from ..populator import NoopPopulator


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
def data_source(noop_populator: NoopPopulator) -> InMemoryDataSource:
    data_source = InMemoryDataSource()
    data_source.populator = noop_populator
    return data_source


def test_new_data_source() -> None:
    data_source = InMemoryDataSource()

    assert data_source.populator == None
    assert data_source.is_prepared == False


def test_find_object(data_source: InMemoryDataSource) -> None:
    obj = ObjectDefinition(id="test-object")
    data_source.add(obj)

    actual = data_source.find_object(obj.id)
    assert actual is not None


def test_find_object_returns_none_for_unknown_object(
    data_source: InMemoryDataSource,
) -> None:
    actual = data_source.find_object("unknown-object")
    assert actual is None


def test_handle(data_source: InMemoryDataSource) -> None:
    obj = ObjectDefinition(id="test-object")

    data_source.add(obj)
    data_source.handle()
    assert len(data_source.populator.queue) == 1


def test_get_object_definition_reference_from_current_data_source(
    data_source: InMemoryDataSource,
) -> None:
    obj = ObjectDefinition(id="test-object")
    data_source.add(obj)

    actual = data_source.get_object_definition_reference(obj.id)
    assert actual == obj


def test_get_object_definition_reference_from_populator_lookup(
    data_source: InMemoryDataSource, mock_populator_lookup: Any
) -> None:
    obj = ObjectDefinition(id="test-object")
    mock_populator_lookup.return_value = obj

    actual = data_source.get_object_definition_reference(obj.id)
    mock_populator_lookup.assert_called_once_with(obj.id)
    assert actual == obj


def test_get_object_definition_reference_raises_type_error_when_object_with_id_not_found(
    data_source: InMemoryDataSource,
) -> None:
    obj = ObjectDefinition(id="test-object")
    with pytest.raises(TypeError):
        data_source.get_object_definition_reference(obj.id)


def test_prepare(data_source: InMemoryDataSource) -> None:
    data_source.prepare()
    assert data_source.is_prepared == True


def test_process(mocker: Any, data_source: InMemoryDataSource) -> None:
    mock_prepare = mocker.patch.object(data_source, "prepare")
    mock_handle = mocker.patch.object(data_source, "handle")

    data_source.process()
    mock_prepare.assert_called_once_with()
    mock_handle.assert_called_once_with()
