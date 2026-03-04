"""Shared parser for dict-based data formats (JSON, YAML).

Both JSON and YAML parse into Python dicts and lists, so the logic for
converting those structures into ``ObjectDefinition``, ``Property``, and
``Query`` instances is identical. This module provides that shared parsing
logic.

Raw dicts are validated through Pydantic schemas (``schemas.data``) before
being converted to internal runtime models.
"""

import logging
from typing import Any, Optional

from .converter import ConverterFactory
from .models import Field, ObjectDefinition, Property, Query
from .schemas import ObjectSchema, PropertySchema, QuerySchema
from .util import strtotype

logger = logging.getLogger("rhapsody.datatools")


# Keys that belong to the PropertySchema and should NOT be treated as
# shorthand property names.
_PROPERTY_SCHEMA_KEYS = frozenset({"name", "value", "type", "ref", "query", "field"})

# Keys that identify object-definition metadata rather than inline properties.
_OBJECT_SCHEMA_KEYS = frozenset(
    {
        "id",
        "name",
        "class",
        "ref",
        "parent",
        "abstract",
        "transient",
        "properties",
        # Kept as metadata for compatibility with existing fixtures.
        "metadata",
    }
)


def _looks_like_implicit_object(data: Any) -> bool:
    """Whether ``data`` looks like an object definition in concise form."""
    return isinstance(data, dict) and ("class" in data or "ref" in data)


def _normalize_embedded_value(value: Any) -> Any:
    """Normalize YAML/JSON-native embedded values to canonical DSL wrappers."""
    if isinstance(value, dict):
        if "object" in value:
            obj = value.get("object")
            if isinstance(obj, dict):
                return {"object": _normalize_object(obj, inline=True)}
            return value
        if "array" in value:
            arr = value.get("array")
            if isinstance(arr, list):
                return {"array": arr}
            return value
        if "map" in value:
            map_value = value.get("map")
            if isinstance(map_value, dict):
                return {"map": map_value}
            return value
        if _looks_like_implicit_object(value):
            return {"object": _normalize_object(value, inline=True)}
        return {"map": value}

    if isinstance(value, list):
        return {"array": value}

    return value


def _normalize_property_from_mapping(prop_name: str, prop_value: Any) -> dict:
    """Normalize one mapping-style property entry into canonical property form.

    Example mapping form:

    .. code-block:: yaml

      properties:
        created:
          type: datetime
          value: 1176747840000
        owner:
          ref: user-cobara
        tags:
          - alpha
          - beta
    """
    if isinstance(prop_value, dict) and set(prop_value.keys()) & _PROPERTY_SCHEMA_KEYS:
        descriptor = dict(prop_value)
        existing_name = descriptor.get("name")
        if existing_name is not None and existing_name != prop_name:
            raise ValueError(
                "Property mapping key/name mismatch. "
                f"Key '{prop_name}' conflicts with descriptor name '{existing_name}'. "
                "Either remove the nested 'name' or make it match the mapping key."
            )
        descriptor["name"] = prop_name
        if "value" in descriptor:
            descriptor["value"] = _normalize_embedded_value(descriptor["value"])
        return descriptor

    return {"name": prop_name, "value": _normalize_embedded_value(prop_value)}


def _normalize_property_mapping(properties: dict) -> list:
    """Normalize mapping-style ``properties`` into canonical property list."""
    return [
        _normalize_property_from_mapping(prop_name, prop_value)
        for prop_name, prop_value in properties.items()
    ]


def _normalize_properties(properties: Any) -> Any:
    """Normalize both list-style and mapping-style property containers."""
    if isinstance(properties, list):
        return _normalize_property_list(properties)
    if isinstance(properties, dict):
        return _normalize_property_mapping(properties)
    return properties


def _normalize_object(data: dict, inline: bool = False) -> dict:
    """Normalize object-definition dicts before schema validation.

    - Converts ``properties`` mapping syntax to canonical list syntax.
    - For inline/implicit objects, converts non-object metadata keys into
      ``properties`` entries.
    """
    normalized = dict(data)

    if "properties" in normalized:
        normalized["properties"] = _normalize_properties(normalized["properties"])

    if inline:
        inline_props = {}
        for key in list(normalized.keys()):
            if key not in _OBJECT_SCHEMA_KEYS:
                inline_props[key] = normalized.pop(key)

        if inline_props:
            existing_properties = normalized.get("properties", [])
            if not isinstance(existing_properties, list):
                existing_properties = _normalize_properties(existing_properties)
            normalized["properties"] = [
                *existing_properties,
                *_normalize_property_mapping(inline_props),
            ]

    return normalized


def _normalize_property(data: dict) -> dict:
    """Normalize a property dict, expanding shorthand notation if detected.

    Shorthand notation allows writing::

        - title: A Dragon's Reign

    instead of the verbose::

        - name: title
          value: A Dragon's Reign

    A dict is treated as shorthand when it has exactly one key and that key
    is not a reserved PropertySchema field (``name``, ``value``, ``type``,
    ``ref``, ``query``, ``field``).

    The shorthand value can also be a dict with a ``ref`` key, which is
    expanded into a ref-based property::

        - owner: {ref: user-cobara}

    becomes::

        {name: "owner", ref: "user-cobara"}

    :param data: A property dict, either in shorthand or standard format.
    :return: A normalized property dict in standard format.
    """
    if not isinstance(data, dict):
        return data  # type: ignore[unreachable]

    keys = set(data.keys())

    # If any reserved schema key is present, this is already standard format.
    if keys & _PROPERTY_SCHEMA_KEYS:
        return data

    # Shorthand: exactly one key that is the property name.
    if len(keys) == 1:
        prop_name = next(iter(keys))
        prop_value = data[prop_name]

        # Shorthand ref: {owner: {ref: "user-cobara"}}
        if (
            isinstance(prop_value, dict)
            and "ref" in prop_value
            and len(prop_value) == 1
        ):
            return {"name": prop_name, "ref": prop_value["ref"]}

        return {"name": prop_name, "value": _normalize_embedded_value(prop_value)}

    return data


def _normalize_property_list(properties: list) -> list:
    """Normalize a list of property dicts, expanding any shorthand entries.

    :param properties: A list of property dicts (shorthand or standard).
    :return: A list of normalized property dicts in standard format.
    """
    if not isinstance(properties, list):
        return properties  # type: ignore[unreachable]
    return [_normalize_property(p) for p in properties]


def parse_object(data: dict, *, implicit: bool = False) -> ObjectDefinition:
    """Parse a dict representing an object into an ``ObjectDefinition``.

    Validates the input through ``ObjectSchema`` before converting to the
    internal ``ObjectDefinition`` model.

    :param data: A dictionary describing the object.
    :param implicit: Whether non-object keys should be treated as inline
        properties (used for concise YAML/JSON embedded object syntax).
    :return: An ``ObjectDefinition``.
    :raises pydantic.ValidationError: If the data does not conform to the schema.
    """
    if isinstance(data, dict):
        data = _normalize_object(data, inline=implicit)

    schema = ObjectSchema.model_validate(data)

    properties = _parse_property_list(schema.properties)

    return ObjectDefinition(
        id=schema.id,
        name=schema.name,
        obj_type=schema.class_,
        properties=properties,
        parent_ref=schema.parent,
        ref=schema.ref,
        is_abstract=schema.abstract,
        is_transient=schema.transient,
    )


def parse_properties(obj_data: dict) -> dict:
    """Parse a list of property dicts from an object's ``properties`` key.

    :param obj_data: The object dict containing a ``properties`` list.
    :return: A dict mapping property names to ``Property`` instances.
    """
    raw_properties = obj_data.get("properties", [])
    if not isinstance(raw_properties, (list, dict)):
        raise TypeError(
            "Expected 'properties' to be a list or mapping, "
            f"got {type(raw_properties).__name__}"
        )
    normalized = _normalize_properties(raw_properties)
    schemas = [PropertySchema.model_validate(p) for p in normalized]
    return _parse_property_list(schemas)


def _parse_property_list(schemas: list[PropertySchema]) -> dict:
    """Convert a list of validated PropertySchema instances to a dict of Property models."""
    props = {}
    for schema in schemas:
        prop = _schema_to_property(schema)
        props[prop.name] = prop
    return props


def parse_property(data: dict) -> Property:
    """Parse a property dict into a ``Property`` instance.

    Supports both standard and shorthand notation. Validates the input
    through ``PropertySchema`` before converting to the internal
    ``Property`` model.

    :param data: A dictionary describing the property.
    :return: A ``Property`` instance.
    :raises pydantic.ValidationError: If the data does not conform to the schema.
    """
    normalized = _normalize_property(data)
    schema = PropertySchema.model_validate(normalized)
    return _schema_to_property(schema)


def _schema_to_property(schema: PropertySchema) -> Property:
    """Convert a validated PropertySchema to an internal Property model."""
    prop_type = schema.type
    try:
        if prop_type is not None:
            prop_type = strtotype(prop_type)
    except Exception:
        pass

    value = _resolve_value(schema.value, schema.type)
    if value is not None and prop_type is None:
        prop_type = type(value)  # type: ignore[assignment]

    field = None
    if schema.field is not None:
        field = Field(schema.field)

    return Property(
        name=schema.name,
        prop_type=prop_type,
        value=value,
        query=schema.query,
        ref=schema.ref,
        field=field,
    )


def _resolve_value(value: Any, value_type: Optional[str] = None) -> Any:
    """Resolve the value from a property schema.

    Handles embedded structures (objects, arrays, maps), native Python types
    from JSON/YAML, and string values that need type conversion.

    For JSON/YAML, primitive types (bool, int, float) are preserved directly
    when no explicit type is specified. When an explicit type is given, the
    value is converted through ``ConverterFactory``.

    :param value: The raw value from the schema.
    :param value_type: An optional explicit type string.
    :return: The resolved value.
    """
    if value is None:
        return None

    # Embedded structures: object, array, map
    if isinstance(value, dict):
        if "object" in value:
            return parse_object(value["object"], implicit=True)
        if "array" in value:
            return parse_array(value["array"])
        if "map" in value:
            return parse_map(value["map"])
        if _looks_like_implicit_object(value):
            return parse_object(value, implicit=True)

    # [SWQ] Native Python types from JSON/YAML are preserved directly when no
    # explicit type override is specified. This avoids the lossy round-trip of
    # converting to string and guessing the type back. When an explicit type
    # IS given, we convert through ConverterFactory to honor the user's intent
    # (e.g. a string "42" with type "int", or an int 1507627800 with type
    # "timestamp").
    if value_type is None:
        # bool check must come before int (bool is a subclass of int in Python)
        if isinstance(value, bool):
            return value
        if isinstance(value, int):
            return value
        if isinstance(value, float):
            return value

    # For string values, or native types with an explicit type override,
    # convert through ConverterFactory.
    if isinstance(value, (int, float, bool)):
        value = str(value)

    if isinstance(value, str):
        return ConverterFactory.get_instance().convert(value, value_type)

    return value


def parse_value(data: dict) -> Any:
    """Interpret the value of a property dict.

    This is the public interface that external code (data sources, tests) may
    call directly. It extracts the ``value`` and ``type`` from the dict and
    delegates to ``_resolve_value``.

    :param data: The property dict.
    :return: The resolved value.
    """
    value = data.get("value")
    value_type = data.get("type")
    return _resolve_value(value, value_type)


def parse_array(data: list) -> list:
    """Parse a list into a Python list, resolving any embedded objects.

    :param data: A list of values.
    :return: A Python list.
    """
    if not isinstance(data, list):
        raise TypeError(f"Expected a list for array, got {type(data).__name__}")

    result: list[Any] = []
    for item in data:
        if isinstance(item, dict) and "object" in item:
            result.append(parse_object(item["object"], implicit=True))
        elif _looks_like_implicit_object(item):
            result.append(parse_object(item, implicit=True))
        elif isinstance(item, dict) and "value" in item:
            result.append(parse_value(item))
        elif isinstance(item, dict):
            result.append(parse_map(item))
        elif isinstance(item, list):
            result.append(parse_array(item))
        else:
            result.append(item)
    return result


def parse_map(data: dict) -> dict:
    """Parse a dict into a Python dict, resolving any embedded objects.

    :param data: A dict of key-value pairs.
    :return: A Python dict.
    """
    if not isinstance(data, dict):
        raise TypeError(f"Expected a dict for map, got {type(data).__name__}")

    result: dict[Any, Any] = {}
    for key, value in data.items():
        if isinstance(value, dict) and "object" in value:
            result[key] = parse_object(value["object"], implicit=True)
        elif _looks_like_implicit_object(value):
            result[key] = parse_object(value, implicit=True)
        elif isinstance(value, dict):
            result[key] = parse_map(value)
        elif isinstance(value, list):
            result[key] = parse_array(value)
        else:
            result[key] = value
    return result


def parse_query(data: dict) -> Optional[Query]:
    """Parse a query dict into a ``Query`` instance.

    Validates the input through ``QuerySchema`` before converting to the
    internal ``Query`` model.

    :param data: A dictionary describing the query.
    :return: A ``Query`` instance or ``None``.
    """
    if not isinstance(data, dict):
        return None  # type: ignore[unreachable]

    schema = QuerySchema.model_validate(data)
    return Query(
        name=schema.id,
        statement=schema.statement,
        result_type=schema.type,
    )
