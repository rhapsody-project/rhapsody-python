from importlib import import_module
from typing import Any, Union

EXTRA_IGNORED_PROPS = ["__dict__", "__module__", "__weakref__"]


def extract_object_properties(obj: object) -> dict:
    ignored_props = dir(object) + EXTRA_IGNORED_PROPS

    props = dict()
    for prop_name in dir(obj):
        if prop_name not in ignored_props:
            prop_value = getattr(obj, prop_name)
            props[prop_name] = prop_value
    return props


def fqcn(obj: Any) -> str:
    obj_class = obj.__class__

    #: If the ``obj`` passed in was already a type, i.e. a non-instantiated
    #: class, then we already have the object's class information. So, we just
    #: use what was passed in, instead.
    if isinstance(type(obj), type):
        obj_class = obj

    module: str = obj_class.__module__

    #: We want to avoid objects in Python's builtins space...
    if module == "builtins":
        return str(obj_class.__qualname__)
    return module + "." + str(obj_class.__qualname__)


def import_from_string(dotted_path: str) -> Any:
    """
    Import a dotted module path and return the attribute/class designated by the
    last name in the path. Raise ImportError if the import failed.
    """
    try:
        module_path, class_name = str(dotted_path).replace("/", ".").rsplit(".", 1)
    except ValueError as err:
        raise ImportError(f"{dotted_path} doesn't look like a module path") from err

    module = import_module(module_path)

    try:
        return getattr(module, class_name)
    except AttributeError as err:
        raise ImportError(
            f'Module "{module_path}" does not define a "{class_name}" attribute/class'
        ) from err


def is_numeric(value: Any) -> bool:
    """Returns whether a passed value is numeric or not.

    :param value: The value to test.
    :return: ``True`` if ``value`` is numeric; otherwise ``False``.
    """
    try:
        if isinstance(value, bool):
            return False
        float(value)
    except Exception:
        return False
    return True


def strtotype(type_as_str: Union[str, type]) -> Any:
    types = dict(
        bool=bool,
        boolean=bool,
        double=float,
        float=float,
        int=int,
        integer=int,
        none=None,
        null=None,
        str=str,
        string=str,
        text=str,
    )
    if isinstance(type_as_str, str):
        if type_as_str not in types.keys():
            raise TypeError(
                f'Unknown type: "{type_as_str}". Cannot convert the string "{type_as_str}" to a Python type.'
            )
        return types.get(type_as_str)
    if isinstance(type(type_as_str), type):
        return type_as_str
    return None
