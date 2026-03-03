from collections import deque

import pytest

from ...cache import Cache
from ...data_source import NoOpDataSource
from ...models import ObjectDefinition
from .. import BasePopulator


class SimpleObject:
    pass


@pytest.fixture
def noop_data_source():
    return NoOpDataSource()


@pytest.fixture
def populator(noop_data_source):
    return BasePopulator(data_sources=[noop_data_source])


def test_new_populator(noop_data_source):
    actual = BasePopulator(data_sources=[noop_data_source])

    assert actual.batch_size == 50
    assert isinstance(actual.data_sources, list)
    assert isinstance(actual.cache, Cache)
    assert isinstance(actual.queue, deque)
    assert len(actual.data_sources) == 1


def test_new_populator_without_data_sources():
    actual = BasePopulator()

    assert actual.batch_size == 50
    assert isinstance(actual.data_sources, list)
    assert isinstance(actual.cache, Cache)
    assert isinstance(actual.queue, deque)
    assert len(actual.data_sources) == 0


def test_run(mocker, populator, noop_data_source):
    prepare_spy = mocker.spy(noop_data_source, "prepare")
    handle_spy = mocker.spy(noop_data_source, "handle")

    populator.run()
    prepare_spy.assert_called_once_with()
    handle_spy.assert_called_once_with()
