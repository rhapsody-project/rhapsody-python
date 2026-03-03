import pytest

from ..models.object import ObjectDefinition
from ..queue import Queue


def test_add():
    queue = Queue()

    item = ObjectDefinition("foo", object())
    queue.add(item)
    assert queue._queue[0] == item


def test_count():
    queue = Queue()

    item = ObjectDefinition("foo", object())
    queue.add(item)
    assert queue.count() == 1

    item = ObjectDefinition("bar", object())
    queue.add(item)
    assert queue.count() == 2

    item = ObjectDefinition("quux", object())
    queue.add(item)
    assert queue.count() == 3
