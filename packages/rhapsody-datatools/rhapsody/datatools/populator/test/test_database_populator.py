from typing import Any

import pytest

from ...data_source import NoOpDataSource
from ...models import ObjectDefinition, Query
from .. import DatabaseAdapter, DatabasePopulator


class NoopDatabaseAdapter(DatabaseAdapter):
    """A no-operation implementation of a database adapter."""

    def add(self, instance: object) -> None:
        pass

    def flush(self) -> None:
        pass

    def query(self, query: Query) -> None:
        pass


class PersistableObject:
    def __init__(self) -> None:
        self.id = None


@pytest.fixture
def data_source() -> NoOpDataSource:
    return NoOpDataSource()


@pytest.fixture
def noop_database_adapter() -> NoopDatabaseAdapter:
    return NoopDatabaseAdapter()


@pytest.fixture
def populator(noop_database_adapter: NoopDatabaseAdapter) -> DatabasePopulator:
    return DatabasePopulator(adapter=noop_database_adapter)


def test_finalize(mocker: Any, populator: DatabasePopulator) -> None:
    flush_spy = mocker.spy(populator.adapter, "flush")

    populator.finalize()
    flush_spy.assert_called_once_with()


def test_query(mocker: Any, populator: DatabasePopulator) -> None:
    spy = mocker.spy(populator, "query")

    query_statement = "SELECT * FROM something WHERE id = 1"
    query = Query("test-obj-from-query", query_statement, result_type=PersistableObject)
    populator.query(query)
    spy.assert_called_once_with(query)


def test_save(mocker: Any, populator: DatabasePopulator) -> None:
    def add_side_effect(instance: object) -> None:
        instance.id = 1  # type: ignore[attr-defined]

    mocker.patch.object(populator.adapter, "add", side_effect=add_side_effect)
    add_spy = mocker.spy(populator.adapter, "add")
    flush_spy = mocker.spy(populator.adapter, "flush")

    obj = ObjectDefinition(id="test-obj", obj_type=PersistableObject)
    instance = PersistableObject()
    populator.cache.append(obj.id, instance)
    populator.queue.append((obj, instance))

    populator.save()
    assert len(populator.persisted_pairs) == 1
    assert len(populator.queue) == 0

    actual = populator.persisted_pairs[obj.id]
    assert actual[0].persisted_id == 1  # This is assigned by the side effect
    assert actual[0].is_persisted == True
    add_spy.assert_called_once_with(instance)
    flush_spy.assert_called_once_with()


def test_save_does_not_persist_any_objects_when_queue_is_empty(
    mocker: Any, populator: DatabasePopulator
) -> None:
    add_spy = mocker.spy(populator.adapter, "add")
    flush_spy = mocker.spy(populator.adapter, "flush")

    populator.save()
    add_spy.assert_not_called()
    flush_spy.assert_not_called()


def test_save_raises_error(mocker: Any, populator: DatabasePopulator) -> None:
    obj = ObjectDefinition(id="test-obj", obj_type=PersistableObject)
    instance = PersistableObject()
    populator.cache.append(obj.id, instance)
    populator.queue.append((obj, instance))

    mocker.patch.object(
        populator,
        "mark_as_persisted",
        side_effect=RuntimeError("Mocked Error for Testing"),
    )
    with pytest.raises(Exception):
        populator.save()


def test_run(
    mocker: Any, populator: DatabasePopulator, data_source: NoOpDataSource
) -> None:
    flush_spy = mocker.spy(populator.adapter, "flush")
    # for data_source in self.data_sources:
    #     self.log.info(f"Preparing data source: {data_source.name}")
    #     data_source.prepare()

    # for data_source in self.data_sources:
    #     self.log.info(f"Processing data source: {data_source.name}")
    #     self.process(data_source)
    # self.finalize()
    populator.run()
    flush_spy.assert_called_once()
