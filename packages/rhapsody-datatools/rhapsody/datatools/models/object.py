from typing import Any, Union

from ..util import extract_object_properties, import_from_string
from .property import Property

EXTRA_IGNORED_PROPS = ["__dict__", "__module__", "__weakref__"]


def _get_props(obj: Any) -> dict:
    raw_props = extract_object_properties(obj)

    props = dict()
    for prop_name, prop_value in raw_props.items():
        prop_type = type(prop_value)
        prop = Property(name=prop_name, prop_type=prop_type, value=prop_value)
        props[prop_name] = prop
    return props


def _get_object_type(class_name_or_type: Union[str, type]) -> Any:
    """Return the object type.

    Given eiher a ``str`` representation of a type, e.g. ``path.to.MyClass``,
    or the actual type, ``MyClass``, this function will return the Python
    type for the object.

    If the ``class_name_or_type`` is a string, the object type will be resolved
    by importing the class definition.
    """
    if isinstance(class_name_or_type, str):
        obj_type = import_from_string(class_name_or_type)
        return obj_type
    return class_name_or_type


class ObjectDefinition:
    """A definition of an object processed by the data tools.

    ``ObjectDefinitions`` are containers. The define an application-or-business
    object in terms of the type (i.e. class) of the object and its properties,
    which can all be processed resulting in an instantiated object.
    """

    def __init__(
        self,
        id: str | None = None,
        name: str | None = None,
        obj_type: Union[str, type, None] = object,
        properties: dict | None = None,
        parent_ref: str | None = None,
        ref: str | None = None,
        is_abstract: bool = False,
        is_transient: bool = False,
    ) -> None:
        #: The ID which identifies this object from others.
        self.id = id

        #: A human-readable name that can also be used to reference this
        #: object.  When present the object is indexed and cached by both
        #: ``id`` and ``name``, allowing downstream fixtures to use
        #: ``ref: <name>`` for readability.
        self.name = name

        #: The ID assigned to the instance at the persistence layer. Once an
        #: object has been persisted, it should receive an identifier in the
        #: database or in the in-memory storage device. That assigned identifier
        #: is captured here, on the object definition's ``persisted_id`` and
        #: used to determine things like whether or not the instance has already
        #: been persisted or not.
        self.persisted_id = None

        #: The type of the defined object.
        self._type = _get_object_type(obj_type) if obj_type is not None else None

        #: Whether the ``ObjectDefinition`` is abstract or not. An abstract object
        #: should not be persisted, but it should be added to the cache.
        self.is_abstract = is_abstract

        #: Whether an object is transient or not. Like ``abstract`` objects,
        #: ``transient`` objects are never queued for persistence.
        self.is_transient = is_transient

        #: A reference, by a data object's ID, to the parent of the
        #: ``ObjectDefinition``. If a parent exists for a data object, the data
        #: MUST inherit all properties from the parent.
        #:
        #: A data object MUST NOT have both a ``parent`` and a ``ref``. This
        #: should raise an error.
        self.parent_ref = parent_ref

        #: A reference to another object to use. A reference object effectively
        #: turns the object node into a symbolic link to another defined object.
        self.ref = ref

        #: The properties of the object.
        self.properties: dict[str, Property] = dict()
        for property in (properties or {}).values():
            self.add_property(property)

    @property
    def is_persisted(self) -> bool:
        """Whether the instance this object definition has been persisted.

        Whether an instance has been persisted or not is a derived computation,
        based on whether or not the ``persisted_id`` is set. If the
        ``persisted_id`` is ``None``, then the instance has not been
        persisted. If it is set, then the instance has been persisted.
        """
        return self.persisted_id is not None

    @classmethod
    def from_instance(
        cls,
        id: str | None = None,
        instance: object = None,
        is_abstract: bool = False,
        is_transient: bool = False,
    ) -> "ObjectDefinition":
        props = _get_props(instance)
        return ObjectDefinition(
            id=id,
            obj_type=type(instance),
            properties=props,
            is_abstract=is_abstract,
            is_transient=is_transient,
        )

    def add_property(self, prop: Property) -> None:
        """ """
        if not isinstance(prop, Property):
            raise TypeError(
                f"Unable to add property: {prop}. ObjectDefinition properties must be an instance of the {type(Property)}."
            )
        self.properties[prop.name] = prop

    def get_properties(self) -> dict[str, Property]:
        return self.properties

    def get_property(self, property_name: str) -> Property:
        return self.properties[property_name]

    def get_type(self) -> Any:
        return self._type

    def has_parent(self) -> bool:
        return self.parent_ref is not None

    def is_persistable(self) -> bool:
        if self.is_abstract or self.is_transient:
            return False
        return True

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(id={self.id}, obj_type={self.get_type()})>"
