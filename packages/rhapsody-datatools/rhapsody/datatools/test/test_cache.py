import pytest

from ..cache import Cache


def test_add() -> None:
    cache = Cache()
    cache.add("foo", object())
    assert cache.count() == 1


def test_add_raises_an_error_if_overwrite_is_false() -> None:
    cache = Cache()
    cache.add("foo", object())

    with pytest.raises(RuntimeError):
        cache.add("foo", "bar", overwrite=False)


def test_contains() -> None:
    cache = Cache()
    assert "foo" not in cache

    cache.add("foo", object())
    assert "foo" in cache


def test_count() -> None:
    cache = Cache()

    cache.add("foo", object())
    assert cache.count() == 1
    assert len(cache) == 1

    cache.add("bar", object())
    assert cache.count() == 2
    assert len(cache) == 2

    cache.add("quux", object())
    assert cache.count() == 3
    assert len(cache) == 3


def test_get() -> None:
    cache = Cache()
    expected = object()

    cache.add("foo", expected)
    assert cache.get("foo") == expected


def test_has() -> None:
    cache = Cache()
    expected = object()

    cache.add("foo", expected)
    assert cache.has("foo") == True
    assert cache.has("bar") == False
