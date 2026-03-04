from typing import Any

import pytest

from ...models import ObjectDefinition, Query
from .. import InMemoryPopulator


class SimpleObject:
    pass


@pytest.fixture
def populator() -> InMemoryPopulator:
    return InMemoryPopulator()


def test_mark_as_persisted(populator: InMemoryPopulator) -> None:
    obj = ObjectDefinition(id="test-obj", obj_type=SimpleObject)
    instance = SimpleObject()
    populator.cache.append(obj.id, instance)

    populator.mark_as_persisted("deadbeef", obj, instance)
    assert len(populator.cache) == 1
    assert len(populator.persisted_pairs) == 1
    assert len(populator.queue) == 0

    actual = populator.cache.get(obj.id)
    assert actual == instance

    actual = populator.persisted_pairs[obj.id]
    assert actual[0].is_persisted == True
    assert actual[0].persisted_id == "deadbeef"


def test_query(populator: InMemoryPopulator) -> None:
    query_statement = "SELECT * FROM something WHERE id = 1"
    query_result = SimpleObject()
    populator.queries[query_statement] = query_result

    query = Query("test-obj-from-query", query_statement, result_type=SimpleObject)
    actual = populator.query(query)
    assert actual == query_result


def test_query_returns_none_if_query_not_found(populator: InMemoryPopulator) -> None:
    query_statement = "SELECT * FROM something WHERE id = 1"
    query_result = SimpleObject()
    populator.queries[query_statement] = query_result

    query = Query("test-unknown-query", "UNKNOWN QUERY", result_type=SimpleObject)
    actual = populator.query(query)
    assert actual is None


def test_save(populator: InMemoryPopulator) -> None:
    obj = ObjectDefinition(id="test-obj", obj_type=SimpleObject)
    instance = SimpleObject()
    populator.cache.append(obj.id, instance)
    populator.queue.append((obj, instance))

    populator.save()
    assert len(populator.cache) == 1
    assert len(populator.memory_store) == 1
    assert len(populator.persisted_pairs) == 1
    assert len(populator.queue) == 0

    actual = populator.persisted_pairs[obj.id]
    assert actual[0].persisted_id == 0  # The index of the item in the in-memory store.
    assert actual[0].is_persisted == True
    assert populator.memory_store[0] == instance


def test_save_does_not_persist_any_objects_when_queue_is_empty(
    populator: InMemoryPopulator,
) -> None:
    populator.save()
    assert len(populator.memory_store) == 0
    assert len(populator.persisted_pairs) == 0
    assert len(populator.queue) == 0


def test_save_raises_error(mocker: Any, populator: InMemoryPopulator) -> None:
    obj = ObjectDefinition(id="test-obj", obj_type=SimpleObject)
    instance = SimpleObject()
    populator.cache.append(obj.id, instance)
    populator.queue.append((obj, instance))

    mocker.patch.object(
        populator,
        "mark_as_persisted",
        side_effect=RuntimeError("Mocked Error for Testing"),
    )
    with pytest.raises(Exception):
        populator.save()
