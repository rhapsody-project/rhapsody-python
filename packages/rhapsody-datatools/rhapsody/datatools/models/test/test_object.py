import pytest

from ...util import fqcn
from ..object import ObjectDefinition
from ..property import Property


class SampleItem:
    def __init__(
        self, foo: int | None = None, bar: str | None = None, quux: bool | None = None
    ):
        self.foo = foo
        self.bar = bar
        self.quux = quux


@pytest.mark.parametrize(
    "is_abstract, is_transient",
    [
        (False, False),
        (True, False),
        (False, True),
    ],
)
def test_new_object_definition(is_abstract: bool, is_transient: bool) -> None:
    obj = ObjectDefinition(
        id="test-object",
        obj_type=SampleItem,
        is_abstract=is_abstract,
        is_transient=is_transient,
    )

    assert obj.id == "test-object"
    assert obj.get_type() == SampleItem
    assert obj.is_abstract is is_abstract
    assert obj.is_transient is is_transient


def test_new_object_definitions_are_different() -> None:
    obj_1 = ObjectDefinition(id="first-object", obj_type=SampleItem)
    obj_1.add_property(Property(name="name", value="first"))

    obj_2 = ObjectDefinition(id="second-object", obj_type=SampleItem)
    obj_2.add_property(Property(name="name", value="second"))

    assert obj_1 is not None
    assert obj_2 is not None
    assert obj_1 != obj_2
    assert obj_1.get_property("name").value == "first"
    assert obj_2.get_property("name").value == "second"


def test_from_instance() -> None:
    instance = SampleItem(foo=123, bar="baz", quux=True)
    obj = ObjectDefinition.from_instance("test-object", instance)

    actual = obj.get_property("foo")
    assert actual is not None
    assert actual.prop_type == int
    assert actual.value == 123

    actual = obj.get_property("bar")
    assert actual is not None
    assert actual.prop_type == str
    assert actual.value == "baz"

    actual = obj.get_property("quux")
    assert actual is not None
    assert actual.prop_type == bool
    assert actual.value == True


def test_add_property() -> None:
    obj = ObjectDefinition()
    prop = Property("foo", value="bar")

    obj.add_property(prop)
    assert obj.get_property("foo") == prop


def test_add_invalid_property() -> None:
    obj = ObjectDefinition()
    with pytest.raises(TypeError):
        obj.add_property(("foo", "bar"))  # type: ignore[arg-type]


@pytest.mark.parametrize("objclass", [SampleItem, fqcn(SampleItem)])
def test_get_type(objclass: object) -> None:
    obj = ObjectDefinition(obj_type=objclass)  # type: ignore[arg-type]

    actual = obj.get_type()
    expected = SampleItem
    assert actual == expected


@pytest.mark.parametrize(
    "parent_ref, expected",
    [
        (ObjectDefinition(id="parent"), True),
        (None, False),
    ],
)
def test_has_parent(parent_ref: ObjectDefinition | None, expected: bool) -> None:
    obj = ObjectDefinition(id="child")
    obj.parent_ref = parent_ref  # type: ignore[assignment]
    assert obj.has_parent() == expected


@pytest.mark.parametrize(
    "is_abstract, is_transient, is_persistable",
    [
        (True, True, False),
        (True, False, False),
        (False, True, False),
        (False, False, True),
    ],
)
def test_is_persistable(
    is_abstract: bool, is_transient: bool, is_persistable: bool
) -> None:
    obj = ObjectDefinition(
        id="test-object", is_abstract=is_abstract, is_transient=is_transient
    )
    assert obj.is_persistable() == is_persistable
