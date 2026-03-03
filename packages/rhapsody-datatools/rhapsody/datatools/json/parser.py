"""JSON parser module.

Re-exports the shared dict parser functions for use with JSON data sources.
Since JSON files are parsed into Python dicts/lists by ``json.load()``, the
parsing logic is identical to YAML and is implemented in ``dict_parser``.
"""

from ..dict_parser import (
    parse_array,
    parse_map,
    parse_object,
    parse_properties,
    parse_property,
    parse_query,
    parse_value,
)

__all__ = [
    "parse_array",
    "parse_map",
    "parse_object",
    "parse_properties",
    "parse_property",
    "parse_query",
    "parse_value",
]
