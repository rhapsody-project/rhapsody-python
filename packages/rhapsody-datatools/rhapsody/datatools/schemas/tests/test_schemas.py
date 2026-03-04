import pytest
from pydantic import ValidationError

from ..data import DataFileSchema, ObjectSchema, PropertySchema, QuerySchema


class TestPropertySchema:
    def test_simple_property(self) -> None:
        schema = PropertySchema(name="greeting", value="hello")
        assert schema.name == "greeting"
        assert schema.value == "hello"
        assert schema.type is None

    def test_typed_property(self) -> None:
        schema = PropertySchema(name="count", value="42", type="int")
        assert schema.type == "int"

    def test_ref_property(self) -> None:
        schema = PropertySchema(name="address", ref="my-address")
        assert schema.ref == "my-address"
        assert schema.value is None

    def test_query_property(self) -> None:
        schema = PropertySchema(name="user", query="{'username': 'admin'}", type="str")
        assert schema.query == "{'username': 'admin'}"

    def test_field_property(self) -> None:
        schema = PropertySchema(name="alias", value="test", field="real_name")
        assert schema.field == "real_name"

    def test_native_int_value(self) -> None:
        schema = PropertySchema(name="count", value=42)
        assert schema.value == 42
        assert schema.type is None

    def test_native_float_value(self) -> None:
        schema = PropertySchema(name="rate", value=3.14)
        assert schema.value == 3.14
        assert schema.type is None

    def test_native_bool_value(self) -> None:
        schema = PropertySchema(name="active", value=True)
        assert schema.value is True
        assert schema.type is None

    def test_none_value(self) -> None:
        schema = PropertySchema(name="empty")
        assert schema.value is None

    def test_name_required(self) -> None:
        with pytest.raises(ValidationError):
            PropertySchema(value="oops")  # type: ignore[call-arg]

    def test_embedded_object_value(self) -> None:
        schema = PropertySchema(
            name="address",
            value={"object": {"class": "my.Address", "properties": []}},
        )
        assert isinstance(schema.value, dict)
        assert "object" in schema.value

    def test_embedded_array_value(self) -> None:
        schema = PropertySchema(
            name="tags",
            value={"array": ["a", "b", "c"]},
        )
        assert isinstance(schema.value, dict)
        assert "array" in schema.value

    def test_embedded_map_value(self) -> None:
        schema = PropertySchema(
            name="meta",
            value={"map": {"k1": "v1"}},
        )
        assert isinstance(schema.value, dict)
        assert "map" in schema.value

    def test_from_dict(self) -> None:
        data = {"name": "foo", "value": "bar"}
        schema = PropertySchema.model_validate(data)
        assert schema.name == "foo"
        assert schema.value == "bar"


class TestObjectSchema:
    def test_simple_object(self) -> None:
        schema = ObjectSchema(class_="my.module.Person", id="person-1")  # type: ignore[call-arg]
        assert schema.class_ == "my.module.Person"
        assert schema.id == "person-1"

    def test_object_from_dict_with_class_key(self) -> None:
        data = {"id": "person-1", "class": "my.module.Person"}
        schema = ObjectSchema.model_validate(data)
        assert schema.class_ == "my.module.Person"
        assert schema.id == "person-1"

    def test_object_with_ref(self) -> None:
        schema = ObjectSchema(ref="other-object")  # type: ignore[call-arg]
        assert schema.ref == "other-object"

    def test_object_abstract(self) -> None:
        schema = ObjectSchema(class_="my.Class", abstract=True)  # type: ignore[call-arg]
        assert schema.abstract is True

    def test_object_transient(self) -> None:
        schema = ObjectSchema(class_="my.Class", transient=True)  # type: ignore[call-arg]
        assert schema.transient is True

    def test_object_with_parent(self) -> None:
        schema = ObjectSchema(class_="my.Class", parent="parent-obj")  # type: ignore[call-arg]
        assert schema.parent == "parent-obj"

    def test_object_with_properties(self) -> None:
        data = {
            "class": "my.Class",
            "properties": [
                {"name": "foo", "value": "bar"},
            ],
        }
        schema = ObjectSchema.model_validate(data)
        assert len(schema.properties) == 1
        assert schema.properties[0].name == "foo"

    def test_no_class_no_ref_raises(self) -> None:
        with pytest.raises(ValidationError, match="class.*ref"):
            ObjectSchema(id="broken")  # type: ignore[call-arg]

    def test_parent_and_ref_raises(self) -> None:
        with pytest.raises(ValidationError, match="parent.*ref"):
            ObjectSchema(parent="p", ref="r")  # type: ignore[call-arg]

    def test_defaults(self) -> None:
        schema = ObjectSchema(class_="my.Class")  # type: ignore[call-arg]
        assert schema.id is None
        assert schema.ref is None
        assert schema.parent is None
        assert schema.abstract is False
        assert schema.transient is False
        assert schema.properties == []


class TestQuerySchema:
    def test_simple_query(self) -> None:
        schema = QuerySchema(
            id="user-query",
            statement="{'username': 'admin'}",
            type="my.models.User",
        )
        assert schema.id == "user-query"
        assert schema.statement == "{'username': 'admin'}"
        assert schema.type == "my.models.User"

    def test_query_all_optional(self) -> None:
        schema = QuerySchema()
        assert schema.id is None
        assert schema.statement is None
        assert schema.type is None

    def test_from_dict(self) -> None:
        data = {"id": "q1", "statement": "query", "type": "my.Type"}
        schema = QuerySchema.model_validate(data)
        assert schema.id == "q1"


class TestDataFileSchema:
    def test_empty_file(self) -> None:
        schema = DataFileSchema()
        assert schema.objects == []
        assert schema.queries == []

    def test_full_file(self) -> None:
        data = {
            "objects": [
                {
                    "id": "person-1",
                    "class": "my.Person",
                    "properties": [
                        {"name": "name", "value": "John"},
                    ],
                },
            ],
            "queries": [
                {"id": "q1", "statement": "lookup", "type": "my.Type"},
            ],
        }
        schema = DataFileSchema.model_validate(data)
        assert len(schema.objects) == 1
        assert len(schema.queries) == 1
        assert schema.objects[0].class_ == "my.Person"
        assert schema.queries[0].id == "q1"

    def test_objects_only(self) -> None:
        data = {
            "objects": [{"class": "my.Class"}],
        }
        schema = DataFileSchema.model_validate(data)
        assert len(schema.objects) == 1
        assert schema.queries == []

    def test_nested_object_in_property(self) -> None:
        data = {
            "objects": [
                {
                    "id": "person-1",
                    "class": "my.Person",
                    "properties": [
                        {"name": "name", "value": "John"},
                        {
                            "name": "address",
                            "value": {
                                "object": {
                                    "class": "my.Address",
                                    "properties": [
                                        {"name": "city", "value": "Boston"},
                                    ],
                                },
                            },
                        },
                    ],
                },
            ],
        }
        schema = DataFileSchema.model_validate(data)
        addr_prop = schema.objects[0].properties[1]
        assert addr_prop.name == "address"
        assert isinstance(addr_prop.value, dict)
        assert "object" in addr_prop.value
