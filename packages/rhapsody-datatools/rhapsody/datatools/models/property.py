from typing import Any


class Property:
    """A property of a data object.

    Properties are an abstraction over values assigned to object fields,
    queries, and references.

    A property, written in simple property notation, assigning a value to a
    named field: ::

      <property name="name" value="Jane Smith" />

    A simple property, assigning an object reference (``harvard-address``) the
    address field: ::

      <property name="address" ref="harvard-address" />

    A property, in expanded property notation, that assigns a reference to
    another object (``harvard-address``) to the address field: ::

      <property name="address">
          <object ref="harvard-address" />
      </property>
    """

    def __init__(
        self,
        name: Any,
        prop_type: Any = None,
        field: Any = None,
        query: Any = None,
        ref: Any = None,
        value: Any = None,
    ) -> None:
        """

        :param name: The name of the property, and by default the name of the
            field on the object.
        :param field: The name of the field on the object, if it is different
            from the name of the property.
        """
        #: The name of the property.
        self.name = name

        #: The type of the property's value.
        self.prop_type = prop_type

        #: The the property's value.
        self.value = value

        #: The query operation to run; if a property references an element that was
        #: previously loaded into the data storage container, you may specify a
        #: lookup query to retrieve that object.
        self._query = query

        #: The name of the object that this property references.
        self._ref = ref

        #: For complex properties, the embedded field to evaluate as the value of
        #: the property.
        self._field = field

    @property
    def field(self) -> Any:
        return self._field

    @property
    def query(self) -> Any:
        return self._query

    @property
    def ref(self) -> Any:
        return self._ref

    def has_field(self) -> bool:
        """Check to see if the property is backed by a field.

        :return: ``True`` if a field was specified on a property; otherwise,
            ``False``.
        """
        return self._field is not None

    def has_query(self) -> bool:
        return self._query is not None

    def has_ref(self) -> bool:
        return self._ref is not None

    def __repr__(self) -> str:
        return (
            f"<{self.__class__.__name__}("
            f"name={self.name}, "
            f"value={repr(self.value)} "
            f"prop_type={self.prop_type} "
            f"ref={self.ref} "
            ")>"
        )
