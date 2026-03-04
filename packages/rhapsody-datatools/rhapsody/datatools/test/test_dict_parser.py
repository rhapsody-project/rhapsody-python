import pytest
from pydantic import ValidationError

from ..dict_parser import (
    _normalize_property,
    _normalize_property_list,
    parse_array,
    parse_map,
    parse_object,
    parse_properties,
    parse_property,
    parse_query,
    parse_value,
)
from ..models import ObjectDefinition, Property, Query
from ..util import fqcn
from .mocks import MockAddress, MockPerson


class TestParseObject:
    def test_parse_simple_object(self) -> None:
        class_name = fqcn(MockPerson)
        data = {
            "id": "person-1",
            "class": class_name,
            "properties": [
                {"name": "name", "value": "John Smith"},
            ],
        }
        result = parse_object(data)

        assert isinstance(result, ObjectDefinition)
        assert result.id == "person-1"
        assert result.get_type() == MockPerson
        assert result.is_abstract is False
        assert result.is_transient is False
        assert "name" in result.properties

    def test_parse_object_with_nested_object(self) -> None:
        person_class = fqcn(MockPerson)
        address_class = fqcn(MockAddress)
        data = {
            "id": "person-1",
            "class": person_class,
            "properties": [
                {"name": "name", "value": "John Smith"},
                {
                    "name": "address",
                    "value": {
                        "object": {
                            "class": address_class,
                            "properties": [
                                {"name": "city", "value": "Cambridge"},
                            ],
                        }
                    },
                },
            ],
        }
        result = parse_object(data)
        address_prop = result.get_property("address")

        assert isinstance(address_prop.value, ObjectDefinition)
        assert address_prop.value.get_type() == MockAddress

    def test_parse_object_with_ref(self) -> None:
        data = {"ref": "other-object"}
        result = parse_object(data)

        assert result.ref == "other-object"

    def test_parse_object_abstract(self) -> None:
        class_name = fqcn(MockPerson)
        data = {
            "id": "abstract-person",
            "class": class_name,
            "abstract": True,
        }
        result = parse_object(data)

        assert result.is_abstract is True

    def test_parse_object_transient(self) -> None:
        class_name = fqcn(MockPerson)
        data = {
            "id": "transient-person",
            "class": class_name,
            "transient": True,
        }
        result = parse_object(data)

        assert result.is_transient is True

    def test_parse_object_parent(self) -> None:
        class_name = fqcn(MockPerson)
        data = {
            "id": "child-person",
            "class": class_name,
            "parent": "parent-person",
        }
        result = parse_object(data)

        assert result.parent_ref == "parent-person"
        assert result.has_parent() is True

    def test_parse_object_no_class_no_ref_raises(self) -> None:
        data = {"id": "broken"}
        with pytest.raises(ValidationError, match="class.*ref"):
            parse_object(data)

    def test_parse_object_parent_and_ref_raises(self) -> None:
        data = {"parent": "p", "ref": "r"}
        with pytest.raises(ValidationError, match="parent.*ref"):
            parse_object(data)

    def test_parse_object_invalid_type_raises(self) -> None:
        with pytest.raises(ValidationError):
            parse_object("not a dict")  # type: ignore[arg-type]

    def test_parse_object_with_mapping_properties(self) -> None:
        class_name = fqcn(MockPerson)
        data = {
            "id": "person-1",
            "class": class_name,
            "properties": {
                "name": "John Smith",
                "age": 30,
            },
        }
        result = parse_object(data)
        assert result.get_property("name").value == "John Smith"
        assert result.get_property("age").value == 30

    def test_parse_object_with_mapping_descriptor_property(self) -> None:
        class_name = fqcn(MockPerson)
        data = {
            "id": "person-1",
            "class": class_name,
            "properties": {
                "created": {"type": "int", "value": "42"},
            },
        }
        result = parse_object(data)
        assert result.get_property("created").value == 42
        assert result.get_property("created").prop_type == int

    def test_parse_object_with_mapping_descriptor_name_conflict_raises(self) -> None:
        class_name = fqcn(MockPerson)
        data = {
            "id": "person-1",
            "class": class_name,
            "properties": {
                "created": {"name": "updated", "type": "int", "value": "42"},
            },
        }
        with pytest.raises(ValueError, match="mapping key/name mismatch"):
            parse_object(data)


class TestParseProperty:
    def test_parse_simple_property(self) -> None:
        data = {"name": "greeting", "value": "hello"}
        result = parse_property(data)

        assert isinstance(result, Property)
        assert result.name == "greeting"
        assert result.value == "hello"

    def test_parse_typed_property(self) -> None:
        data = {"name": "count", "value": "42", "type": "int"}
        result = parse_property(data)

        assert result.value == 42
        assert result.prop_type == int

    def test_parse_boolean_property(self) -> None:
        data = {"name": "active", "value": "true", "type": "bool"}
        result = parse_property(data)

        assert result.value is True

    def test_parse_ref_property(self) -> None:
        data = {"name": "address", "ref": "my-address"}
        result = parse_property(data)

        assert result.ref == "my-address"
        assert result.value is None

    def test_parse_query_property(self) -> None:
        data = {"name": "user", "query": "{'username': 'admin'}", "type": "str"}
        result = parse_property(data)

        assert result.query == "{'username': 'admin'}"

    def test_parse_field_property(self) -> None:
        data = {"name": "alias", "value": "test", "field": "real_name"}
        result = parse_property(data)

        assert result.field is not None
        assert result.has_field() is True

    def test_parse_property_no_name_raises(self) -> None:
        data = {"value": "oops"}
        with pytest.raises(ValidationError):
            parse_property(data)

    def test_parse_property_invalid_type_raises(self) -> None:
        with pytest.raises(ValidationError):
            parse_property("not a dict")  # type: ignore[arg-type]


class TestParseValue:
    def test_parse_string_value(self) -> None:
        data = {"name": "x", "value": "hello"}
        result = parse_value(data)
        assert result == "hello"

    def test_parse_none_value(self) -> None:
        data = {"name": "x"}
        result = parse_value(data)
        assert result is None

    def test_parse_embedded_object_value(self) -> None:
        class_name = fqcn(MockAddress)
        data = {
            "name": "address",
            "value": {
                "object": {
                    "class": class_name,
                    "properties": [
                        {"name": "city", "value": "Boston"},
                    ],
                }
            },
        }
        result = parse_value(data)
        assert isinstance(result, ObjectDefinition)

    def test_parse_embedded_array_value(self) -> None:
        data = {
            "name": "tags",
            "value": {"array": ["alpha", "beta", "gamma"]},
        }
        result = parse_value(data)
        assert result == ["alpha", "beta", "gamma"]

    def test_parse_embedded_map_value(self) -> None:
        data = {
            "name": "metadata",
            "value": {"map": {"key1": "val1", "key2": "val2"}},
        }
        result = parse_value(data)
        assert result == {"key1": "val1", "key2": "val2"}

    def test_parse_int_value(self) -> None:
        data = {"name": "count", "value": 42}
        result = parse_value(data)
        assert result == 42

    def test_parse_bool_value(self) -> None:
        data = {"name": "active", "value": True, "type": "bool"}
        result = parse_value(data)
        assert result is True


class TestNativeTypeInference:
    """Tests for primitive type inference from JSON/YAML native types.

    When JSON/YAML parsers produce native Python types (int, float, bool),
    the ``type`` attribute should be optional and the type should be
    inferred automatically.
    """

    def test_native_int_without_type(self) -> None:
        """An int value from JSON/YAML should be preserved as int."""
        data = {"name": "count", "value": 42}
        result = parse_property(data)
        assert result.value == 42
        assert result.prop_type == int

    def test_native_float_without_type(self) -> None:
        """A float value from JSON/YAML should be preserved as float."""
        data = {"name": "rate", "value": 3.14}
        result = parse_property(data)
        assert result.value == 3.14
        assert result.prop_type == float

    def test_native_bool_true_without_type(self) -> None:
        """A True value from JSON/YAML should be preserved as bool."""
        data = {"name": "active", "value": True}
        result = parse_property(data)
        assert result.value is True
        assert result.prop_type == bool

    def test_native_bool_false_without_type(self) -> None:
        """A False value from JSON/YAML should be preserved as bool."""
        data = {"name": "deleted", "value": False}
        result = parse_property(data)
        assert result.value is False
        assert result.prop_type == bool

    def test_native_int_with_explicit_type_override(self) -> None:
        """An int with explicit type 'timestamp' should be converted."""
        data = {"name": "created_at", "value": 1507627800, "type": "timestamp"}
        result = parse_property(data)
        assert result.value == 1507627800

    def test_native_int_with_string_type_override(self) -> None:
        """An int with explicit type 'string' should be converted to string."""
        data = {"name": "code", "value": 42, "type": "string"}
        result = parse_property(data)
        assert result.value == "42"
        assert result.prop_type == str

    def test_string_value_without_type_is_string(self) -> None:
        """A string value should remain a string."""
        data = {"name": "greeting", "value": "hello"}
        result = parse_property(data)
        assert result.value == "hello"
        assert result.prop_type == str

    def test_none_value_without_type(self) -> None:
        """A None value should remain None."""
        data = {"name": "empty"}
        result = parse_property(data)
        assert result.value is None

    def test_negative_int_without_type(self) -> None:
        """A negative int should be preserved."""
        data = {"name": "offset", "value": -20}
        result = parse_property(data)
        assert result.value == -20
        assert result.prop_type == int

    def test_zero_without_type(self) -> None:
        """Zero should be preserved as int."""
        data = {"name": "count", "value": 0}
        result = parse_property(data)
        assert result.value == 0
        assert result.prop_type == int

    def test_negative_float_without_type(self) -> None:
        """A negative float should be preserved."""
        data = {"name": "temp", "value": -3.5}
        result = parse_property(data)
        assert result.value == -3.5
        assert result.prop_type == float


class TestParseArray:
    def test_parse_simple_array(self) -> None:
        data = ["alpha", "beta", "gamma"]
        result = parse_array(data)
        assert result == ["alpha", "beta", "gamma"]

    def test_parse_array_with_embedded_object(self) -> None:
        class_name = fqcn(MockAddress)
        data = [
            {"object": {"class": class_name, "properties": []}},
        ]
        result = parse_array(data)
        assert len(result) == 1
        assert isinstance(result[0], ObjectDefinition)

    def test_parse_array_invalid_type_raises(self) -> None:
        with pytest.raises(TypeError):
            parse_array("not a list")  # type: ignore[arg-type]


class TestParseMap:
    def test_parse_simple_map(self) -> None:
        data = {"key1": "val1", "key2": "val2"}
        result = parse_map(data)
        assert result == {"key1": "val1", "key2": "val2"}

    def test_parse_map_with_embedded_object(self) -> None:
        class_name = fqcn(MockAddress)
        data = {
            "home": {"object": {"class": class_name, "properties": []}},
        }
        result = parse_map(data)
        assert isinstance(result["home"], ObjectDefinition)

    def test_parse_map_invalid_type_raises(self) -> None:
        with pytest.raises(TypeError):
            parse_map("not a dict")  # type: ignore[arg-type]


class TestParseQuery:
    def test_parse_query(self) -> None:
        data = {
            "id": "user-query",
            "statement": "{'username': 'admin'}",
            "type": "my.models.User",
        }
        result = parse_query(data)

        assert isinstance(result, Query)
        assert result.name == "user-query"
        assert result.statement == "{'username': 'admin'}"
        assert result.result_type == "my.models.User"

    def test_parse_query_invalid_type(self) -> None:
        result = parse_query("not a dict")  # type: ignore[arg-type]
        assert result is None


class TestParseProperties:
    def test_parse_properties(self) -> None:
        data = {
            "properties": [
                {"name": "name", "value": "John"},
                {"name": "age", "value": "30", "type": "int"},
            ]
        }
        result = parse_properties(data)

        assert len(result) == 2
        assert "name" in result
        assert "age" in result
        assert result["name"].value == "John"
        assert result["age"].value == 30

    def test_parse_properties_empty(self) -> None:
        data: dict[str, list[object]] = {"properties": []}
        result = parse_properties(data)
        assert result == {}

    def test_parse_properties_invalid_type_raises(self) -> None:
        data = {"properties": "not a list"}
        with pytest.raises(TypeError):
            parse_properties(data)

    def test_parse_properties_mapping(self) -> None:
        data = {
            "properties": {
                "title": "Hello",
                "count": {"type": "int", "value": "42"},
                "owner": {"ref": "user-cobara"},
            }
        }
        result = parse_properties(data)
        assert len(result) == 3
        assert result["title"].value == "Hello"
        assert result["count"].value == 42
        assert result["owner"].ref == "user-cobara"


class TestNormalizeProperty:
    """Tests for the shorthand property normalization layer."""

    def test_shorthand_string_value(self) -> None:
        """``{title: "Hello"}`` → ``{name: "title", value: "Hello"}``."""
        result = _normalize_property({"title": "Hello"})
        assert result == {"name": "title", "value": "Hello"}

    def test_shorthand_int_value(self) -> None:
        """``{order: 1}`` → ``{name: "order", value: 1}``."""
        result = _normalize_property({"order": 1})
        assert result == {"name": "order", "value": 1}

    def test_shorthand_bool_value(self) -> None:
        """``{archived: true}`` → ``{name: "archived", value: True}``."""
        result = _normalize_property({"archived": True})
        assert result == {"name": "archived", "value": True}

    def test_shorthand_float_value(self) -> None:
        """``{rate: 3.14}`` → ``{name: "rate", value: 3.14}``."""
        result = _normalize_property({"rate": 3.14})
        assert result == {"name": "rate", "value": 3.14}

    def test_shorthand_none_value(self) -> None:
        """``{description: null}`` → ``{name: "description", value: None}``."""
        result = _normalize_property({"description": None})
        assert result == {"name": "description", "value": None}

    def test_shorthand_ref(self) -> None:
        """``{owner: {ref: "user-cobara"}}`` → ``{name: "owner", ref: "user-cobara"}``."""
        result = _normalize_property({"owner": {"ref": "user-cobara"}})
        assert result == {"name": "owner", "ref": "user-cobara"}

    def test_shorthand_native_list(self) -> None:
        """``{tags: [a, b]}`` → ``{name: "tags", value: {array: [a, b]}}``."""
        result = _normalize_property({"tags": ["alpha", "beta"]})
        assert result == {"name": "tags", "value": {"array": ["alpha", "beta"]}}

    def test_shorthand_list_of_refs(self) -> None:
        """A native list of ref dicts is wrapped in an array."""
        result = _normalize_property(
            {"members": [{"ref": "member-a"}, {"ref": "member-b"}]}
        )
        assert result == {
            "name": "members",
            "value": {"array": [{"ref": "member-a"}, {"ref": "member-b"}]},
        }

    def test_shorthand_embedded_object(self) -> None:
        """A dict with an ``object`` key is passed through as a value."""
        inner = {"object": {"class": "my.Model", "properties": []}}
        result = _normalize_property({"narrative": inner})
        assert result == {"name": "narrative", "value": inner}

    def test_shorthand_embedded_array(self) -> None:
        """A dict with an ``array`` key is passed through as a value."""
        inner = {"array": ["x", "y"]}
        result = _normalize_property({"items": inner})
        assert result == {"name": "items", "value": inner}

    def test_shorthand_embedded_map(self) -> None:
        """A dict with a ``map`` key is passed through as a value."""
        inner = {"map": {"k": "v"}}
        result = _normalize_property({"metadata": inner})
        assert result == {"name": "metadata", "value": inner}

    def test_shorthand_plain_dict_becomes_map(self) -> None:
        """Plain dict shorthand values normalize to an embedded map wrapper."""
        result = _normalize_property({"metadata": {"k": "v"}})
        assert result == {"name": "metadata", "value": {"map": {"k": "v"}}}

    def test_standard_format_passes_through(self) -> None:
        """A standard-format property dict is returned unchanged."""
        data = {"name": "title", "value": "Hello", "type": "str"}
        result = _normalize_property(data)
        assert result is data  # Same object, not a copy

    def test_standard_ref_format_passes_through(self) -> None:
        """A standard ref property is returned unchanged."""
        data = {"name": "owner", "ref": "user-cobara"}
        result = _normalize_property(data)
        assert result is data

    def test_standard_name_only_passes_through(self) -> None:
        """``{name: "x"}`` is standard format (name is a reserved key)."""
        data = {"name": "x"}
        result = _normalize_property(data)
        assert result is data

    def test_non_dict_passes_through(self) -> None:
        """Non-dict values are returned as-is."""
        assert _normalize_property("hello") == "hello"  # type: ignore[arg-type, comparison-overlap]
        assert _normalize_property(42) == 42  # type: ignore[arg-type, comparison-overlap]

    def test_multi_key_non_schema_dict_passes_through(self) -> None:
        """A dict with multiple non-schema keys is returned as-is."""
        data = {"foo": 1, "bar": 2}
        result = _normalize_property(data)
        assert result is data


class TestNormalizePropertyList:
    """Tests for normalizing a list of mixed shorthand/standard properties."""

    def test_mixed_list(self) -> None:
        """A list with both shorthand and standard properties."""
        data = [
            {"title": "Hello"},
            {"name": "count", "value": 42},
            {"owner": {"ref": "user-cobara"}},
        ]
        result = _normalize_property_list(data)
        assert result == [
            {"name": "title", "value": "Hello"},
            {"name": "count", "value": 42},
            {"name": "owner", "ref": "user-cobara"},
        ]

    def test_non_list_passes_through(self) -> None:
        """Non-list input is returned as-is."""
        assert _normalize_property_list("not a list") == "not a list"  # type: ignore[arg-type, comparison-overlap]


class TestShorthandParseProperty:
    """Tests that ``parse_property`` works with shorthand input dicts."""

    def test_shorthand_string(self) -> None:
        result = parse_property({"title": "Hello"})
        assert result.name == "title"
        assert result.value == "Hello"
        assert result.prop_type == str

    def test_shorthand_int(self) -> None:
        result = parse_property({"order": 5})
        assert result.name == "order"
        assert result.value == 5
        assert result.prop_type == int

    def test_shorthand_bool(self) -> None:
        result = parse_property({"active": True})
        assert result.name == "active"
        assert result.value is True
        assert result.prop_type == bool

    def test_shorthand_ref(self) -> None:
        result = parse_property({"owner": {"ref": "user-cobara"}})
        assert result.name == "owner"
        assert result.ref == "user-cobara"
        assert result.value is None

    def test_shorthand_native_list(self) -> None:
        result = parse_property({"tags": ["alpha", "beta", "gamma"]})
        assert result.name == "tags"
        assert result.value == ["alpha", "beta", "gamma"]


class TestShorthandParseObject:
    """Tests that ``parse_object`` works when properties use shorthand syntax."""

    def test_object_with_shorthand_properties(self) -> None:
        """Shorthand properties use non-reserved keys as the property name."""
        class_name = fqcn(MockPerson)
        data = {
            "id": "person-1",
            "class": class_name,
            "properties": [
                {"title": "Dr."},
                {"age": 42},
            ],
        }
        result = parse_object(data)
        assert isinstance(result, ObjectDefinition)
        assert result.get_property("title").value == "Dr."
        assert result.get_property("age").value == 42

    def test_object_with_mixed_properties(self) -> None:
        """Mix of standard ``name``-keyed props and shorthand props."""
        class_name = fqcn(MockPerson)
        data = {
            "id": "person-1",
            "class": class_name,
            "properties": [
                {"name": "name", "value": "John Smith"},
                {"age": 30},
            ],
        }
        result = parse_object(data)
        assert result.get_property("name").value == "John Smith"
        assert result.get_property("age").value == 30

    def test_object_with_shorthand_ref_property(self) -> None:
        class_name = fqcn(MockPerson)
        data = {
            "id": "person-1",
            "class": class_name,
            "properties": [
                {"name": "name", "value": "John Smith"},
                {"address": {"ref": "mit-address"}},
            ],
        }
        result = parse_object(data)
        assert result.get_property("name").value == "John Smith"
        assert result.get_property("address").ref == "mit-address"

    def test_object_with_shorthand_nested_object(self) -> None:
        person_class = fqcn(MockPerson)
        address_class = fqcn(MockAddress)
        data = {
            "id": "person-1",
            "class": person_class,
            "properties": [
                {"name": "name", "value": "John Smith"},
                {
                    "address": {
                        "object": {
                            "class": address_class,
                            "properties": [
                                {"city": "Cambridge"},
                                {"state": "MA"},
                            ],
                        }
                    }
                },
            ],
        }
        result = parse_object(data)
        address_prop = result.get_property("address")
        assert isinstance(address_prop.value, ObjectDefinition)
        assert address_prop.value.get_type() == MockAddress
        # Verify nested shorthand also works
        assert address_prop.value.get_property("city").value == "Cambridge"
        assert address_prop.value.get_property("state").value == "MA"

    def test_object_with_shorthand_native_list(self) -> None:
        class_name = fqcn(MockPerson)
        data = {
            "id": "person-1",
            "class": class_name,
            "properties": [
                {"name": "name", "value": "John Smith"},
                {"tags": ["admin", "user"]},
            ],
        }
        result = parse_object(data)
        assert result.get_property("tags").value == ["admin", "user"]

    def test_object_with_shorthand_implicit_nested_object(self) -> None:
        person_class = fqcn(MockPerson)
        address_class = fqcn(MockAddress)
        data = {
            "id": "person-1",
            "class": person_class,
            "properties": [
                {
                    "address": {
                        "class": address_class,
                        "city": "Cambridge",
                        "state": "MA",
                    }
                },
            ],
        }
        result = parse_object(data)
        address_prop = result.get_property("address")
        assert isinstance(address_prop.value, ObjectDefinition)
        assert address_prop.value.get_type() == MockAddress
        assert address_prop.value.get_property("city").value == "Cambridge"
        assert address_prop.value.get_property("state").value == "MA"


class TestShorthandParseProperties:
    """Tests that ``parse_properties`` works with shorthand input."""

    def test_shorthand_properties(self) -> None:
        data = {
            "properties": [
                {"title": "Hello"},
                {"order": 1},
                {"archived": False},
            ]
        }
        result = parse_properties(data)
        assert len(result) == 3
        assert result["title"].value == "Hello"
        assert result["order"].value == 1
        assert result["archived"].value is False

    def test_mixed_shorthand_and_standard(self) -> None:
        data = {
            "properties": [
                {"title": "Hello"},
                {"name": "count", "value": 42, "type": "int"},
                {"owner": {"ref": "user-cobara"}},
            ]
        }
        result = parse_properties(data)
        assert len(result) == 3
        assert result["title"].value == "Hello"
        assert result["count"].value == 42
        assert result["owner"].ref == "user-cobara"
