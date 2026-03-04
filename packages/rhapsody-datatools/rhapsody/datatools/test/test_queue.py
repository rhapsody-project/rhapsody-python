from ..models.object import ObjectDefinition
from ..queue import Queue


def test_add() -> None:
    queue = Queue()

    item = ObjectDefinition("foo", object())  # type: ignore[arg-type]
    queue.add(item)
    assert queue._queue[0] == item


def test_count() -> None:
    queue = Queue()

    item = ObjectDefinition("foo", object())  # type: ignore[arg-type]
    queue.add(item)
    assert queue.count() == 1

    item = ObjectDefinition("bar", object())  # type: ignore[arg-type]
    queue.add(item)
    assert queue.count() == 2

    item = ObjectDefinition("quux", object())  # type: ignore[arg-type]
    queue.add(item)
    assert queue.count() == 3
