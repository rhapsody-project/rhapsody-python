from typing import Any


class Field:
    """A field on an object.

    If a field is keyed or indexed, as with a dictionary or an array, you can
    access a specific value in the object by using a key, e.g. for a dictionary
    field on an object ``foo`` with a value at ``foo["bar"]`` you would
    construct the ``Field`` in the following way to access it::

        Field("foo", key="bar")

    :param name: The name of the field.
    :param key: If a field is keyed/indexed, the key to the value for the field.
    """

    def __init__(self, name: str, key: Any = None) -> None:
        self.name = name
        self.key = key

    def resolve(self, obj: object) -> Any:
        value = getattr(obj, self.name)
        if self.key and (isinstance(value, dict) or isinstance(value, list)):
            if self.key not in value:
                raise IndexError(
                    f"The index: {self.key} does not exist for the object "
                    f"property: {self.name} on the object: {type(obj).__name__}"
                )
            return value[self.key]
        return value
