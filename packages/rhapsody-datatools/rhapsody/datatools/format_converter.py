"""Format conversion utilities for rhapsody data fixture files.

Converts between XML, JSON, and YAML representations of rhapsody
data fixture files. The conversion preserves the full structure
including embedded objects, arrays, maps, references, and queries.
"""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from typing import Any

import yaml  # type: ignore[import-untyped]


def xml_element_to_value(el: ET.Element) -> Any:
    """Convert an XML property element's value to a Python-native value.

    Handles: attribute values, embedded objects, arrays, maps, and text.
    """
    # If the element has a ``value`` attribute, use it directly
    value = el.get("value")
    if value is not None:
        value_type = el.get("type")
        return _coerce_value(value, value_type)

    # Check for child elements
    children = list(el)
    if children:
        first_child = children[0]
        tag = first_child.tag
        if tag == "array":
            return {"array": _convert_array(first_child)}
        if tag == "map":
            return {"map": _convert_map(first_child)}
        if tag == "object":
            return {"object": _convert_object_element(first_child)}

    # Fall back to text content
    text = el.text
    if text and text.strip():
        value_type = el.get("type")
        return _coerce_value(text.strip(), value_type)
    return None


def _coerce_value(value: str, value_type: str | None) -> Any:
    """Coerce a string value to its appropriate Python type."""
    if value_type == "bool":
        return value.strip().lower() in ("true", "yes", "1")
    if value_type == "int":
        return int(value)
    if value_type == "float":
        return float(value)
    if value_type in ("None", "NoneType"):
        if value.strip().lower() in ("null", "none"):
            return None
    if value_type == "datetime":
        # Preserve as integer timestamp
        return int(value)
    return value


def _convert_array(el: ET.Element) -> list:
    """Convert an <array> element to a list."""
    items = []
    for child in el.findall("value"):
        # Check if the value contains an embedded object
        obj_child = child.find("object")
        if obj_child is not None:
            items.append({"object": _convert_object_element(obj_child)})
        else:
            items.append(xml_element_to_value(child))
    return items


def _convert_map(el: ET.Element) -> dict:
    """Convert a <map> element to a dict."""
    result: dict[str, Any] = {}
    for child in el.findall("value"):
        key = child.get("key")
        if key is None:
            continue
        # Check for embedded object
        obj_child = child.find("object")
        if obj_child is not None:
            result[key] = {"object": _convert_object_element(obj_child)}
        else:
            text = child.text
            result[key] = text.strip() if text and text.strip() else None
    return result


def _convert_object_element(el: ET.Element) -> dict:
    """Convert an <object> XML element to a dict (for embedding)."""
    data: dict[str, Any] = {}
    if el.get("id"):
        data["id"] = el.get("id")
    if el.get("class"):
        data["class"] = el.get("class")
    if el.get("ref"):
        data["ref"] = el.get("ref")
    if el.get("parent"):
        data["parent"] = el.get("parent")

    props = el.findall("property")
    if props:
        data["properties"] = [_convert_property_element(p) for p in props]
    return data


def _convert_property_element(el: ET.Element) -> dict:
    """Convert a <property> XML element to a dict."""
    data = {}
    if el.get("name"):
        data["name"] = el.get("name")
    if el.get("type"):
        data["type"] = el.get("type")
    if el.get("ref"):
        data["ref"] = el.get("ref")
    if el.get("query"):
        data["query"] = el.get("query")
    if el.get("field"):
        data["field"] = el.get("field")

    value = xml_element_to_value(el)
    if value is not None:
        data["value"] = value

    return data


def xml_file_to_dict(xml_path: str) -> dict:
    """Parse an XML fixture file and return a dict in the YAML/JSON format.

    :param xml_path: Path to the XML fixture file.
    :return: A dict with ``objects`` and optionally ``queries`` keys.
    """
    tree = ET.parse(xml_path)
    root = tree.getroot()

    result: dict[str, Any] = {"objects": []}

    # Parse queries
    queries = []
    for query_el in root.findall("query"):
        q = {}
        if query_el.get("id"):
            q["id"] = query_el.get("id")
        if query_el.get("statement"):
            q["statement"] = query_el.get("statement")
        if query_el.get("type"):
            q["type"] = query_el.get("type")
        queries.append(q)
    if queries:
        result["queries"] = queries

    # Parse objects
    for obj_el in root.findall("object"):
        obj_data = _convert_object_element(obj_el)
        result["objects"].append(obj_data)

    return result


def xml_file_to_yaml(xml_path: str, yaml_path: str) -> None:
    """Convert an XML fixture file to YAML format.

    :param xml_path: Path to the input XML fixture file.
    :param yaml_path: Path to the output YAML fixture file.
    """
    data = xml_file_to_dict(xml_path)
    with open(yaml_path, "w", encoding="utf-8") as f:
        yaml.dump(
            data,
            f,
            default_flow_style=False,
            allow_unicode=True,
            sort_keys=False,
            width=120,
        )


def xml_file_to_json(xml_path: str, json_path: str) -> None:
    """Convert an XML fixture file to JSON format.

    :param xml_path: Path to the input XML fixture file.
    :param json_path: Path to the output JSON fixture file.
    """
    data = xml_file_to_dict(xml_path)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
