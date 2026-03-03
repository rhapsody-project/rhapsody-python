"""XML-specific parser for data fixture files.

The XML parser converts XML elements into intermediate dict structures,
validates them through the shared Pydantic schemas, and then converts
them to internal runtime models (``ObjectDefinition``, ``Property``, etc.).

XML has unique structural concerns (child elements vs attributes, text
content) that require format-specific conversion logic before the shared
validation layer can be applied.
"""

import logging
from xml.etree.ElementTree import Element, tostring

from ..converter import ConverterFactory
from ..models import Field, ObjectDefinition, Property, Query
from ..parser import BaseParser
from ..schemas import ObjectSchema, PropertySchema, QuerySchema
from ..util import is_numeric, strtotype

logger = logging.getLogger("rhapsody.datatools.xml")


# ---------------------------------------------------------------------------
# XML → dict conversion helpers
# ---------------------------------------------------------------------------


def xml_object_to_dict(el: Element) -> dict:
    """Convert an ``<object>`` XML element to a dict matching ``ObjectSchema``.

    :param el: The XML ``<object>`` element.
    :return: A dict suitable for ``ObjectSchema.model_validate()``.
    """
    data = {}

    if el.get("id") is not None:
        data["id"] = el.get("id")
    if el.get("name") is not None:
        data["name"] = el.get("name")
    if el.get("class") is not None:
        data["class"] = el.get("class")
    if el.get("ref") is not None:
        data["ref"] = el.get("ref")
    if el.get("parent") is not None:
        data["parent"] = el.get("parent")

    abstract = el.get("abstract")
    if abstract is not None:
        data["abstract"] = abstract.strip().lower() in ("true", "yes")

    transient = el.get("transient")
    if transient is not None:
        data["transient"] = transient.strip().lower() in ("true", "yes")

    # Convert child <property> elements
    property_elements = el.findall("./property")
    if property_elements:
        data["properties"] = [xml_property_to_dict(p) for p in property_elements]

    return data


def xml_property_to_dict(el: Element) -> dict:
    """Convert a ``<property>`` XML element to a dict matching ``PropertySchema``.

    :param el: The XML ``<property>`` element.
    :return: A dict suitable for ``PropertySchema.model_validate()``.
    """
    data = {}

    if el.get("name") is not None:
        data["name"] = el.get("name")
    if el.get("type") is not None:
        data["type"] = el.get("type")
    if el.get("ref") is not None:
        data["ref"] = el.get("ref")
    if el.get("query") is not None:
        data["query"] = el.get("query")
    if el.get("field") is not None:
        data["field"] = el.get("field")
    if el.get("value") is not None:
        data["value"] = el.get("value")

    return data


def xml_query_to_dict(el: Element) -> dict:
    """Convert a ``<query>`` XML element to a dict matching ``QuerySchema``.

    :param el: The XML ``<query>`` element.
    :return: A dict suitable for ``QuerySchema.model_validate()``.
    """
    data = {}
    if el.get("id") is not None:
        data["id"] = el.get("id")
    if el.get("statement") is not None:
        data["statement"] = el.get("statement")
    if el.get("type") is not None:
        data["type"] = el.get("type")
    return data


# ---------------------------------------------------------------------------
# Legacy parser classes (XML element validation + attribute parsing)
# ---------------------------------------------------------------------------


class ObjectDefinitionParser(BaseParser):
    """Parses an ``<object>`` XML element into an ``ObjectDefinition``.

    This parser handles XML-specific validation (element type, tag name)
    and then converts the element to a dict, validates it through the
    shared ``ObjectSchema``, and builds the ``ObjectDefinition``.
    """

    def __init__(self):
        super().__init__()
        self.elements = ["object"]

    def parse(self, xml):
        self.is_valid(xml)
        return self.make_object_definition(xml)

    def make_object_definition(self, xml: Element):
        # Convert XML element to a dict and validate through shared schema
        data = xml_object_to_dict(xml)
        schema = ObjectSchema.model_validate(data)

        # Build properties using the XML-specific property parsing
        # (handles child elements, text content, embedded objects)
        properties = parse_properties(xml)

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

    def is_valid(self, xml):
        """Asserts that the supplied ``xml`` is valid.

        The XML will be valid if it represents a data object.
        """
        if xml is None:
            raise TypeError("Unable to parse: None.")

        if not isinstance(xml, Element):
            raise TypeError(f"Invalid input. {type(self).__name__} expects an Element")

        tag = xml.tag
        if tag not in self.elements:
            raise RuntimeError(
                f"The element: {tag} was not a valid object-element and could "
                f"not be parsed by {type(self).__name__}."
            )

        attrib_class = xml.get("class")
        attrib_ref = xml.get("ref")
        if (attrib_class is None) and (attrib_ref is None):
            raise ValueError(
                "An object must have either the 'class' or 'ref' attributes "
                "specified. Could not find either attributes in XML: "
                f"{tostring(xml, encoding='unicode')}"
            )

        attrib_parent = xml.get("parent")
        if attrib_parent and attrib_ref:
            raise ValueError(
                "Found 'parent' and 'ref' attributes both defined on the same "
                "XML object. Please use one or the other. XML: "
                f"{tostring(xml, encoding='unicode')}"
            )


class PropertyParser(BaseParser):
    """Parses a ``<property>`` XML element into a ``Property``.

    Handles XML-specific concerns: attribute parsing, child element
    inspection for embedded objects/arrays/maps, and text content fallback.
    """

    def __init__(self):
        super().__init__()
        self.elements = ["property"]

    def is_valid(self, xml):
        if xml is None:
            raise TypeError("Unable to parse: None.")

        if not isinstance(xml, Element):
            raise TypeError(f"Invalid input. {type(self).__name__} expects an Element")

        if xml.tag not in self.elements:
            raise RuntimeError(
                f"The element: {xml.tag} was not a valid property-element and could "
                f"not be parsed by {type(self).__name__}."
            )

    def parse(self, xml: Element):
        self.is_valid(xml)
        self.parse_attributes(xml)
        prop = self.make_property(xml)
        return prop

    def parse_attributes(self, xml: Element):
        self.attributes = xml.attrib
        for name in self.attributes.keys():
            key = str(name).lower().strip()
            self.attributes_map[key] = name

    def make_property(self, xml: Element):
        """Return a property instance.

        Every property must have a name. The property dict is validated
        through the shared ``PropertySchema`` for structural validation,
        then the XML-specific value parsing handles embedded elements.
        """
        # Validate structural attributes through shared schema
        data = xml_property_to_dict(xml)
        schema = PropertySchema.model_validate(data)

        name = schema.name

        prop_type = schema.type
        try:
            if prop_type is not None:
                prop_type = strtotype(prop_type)
        except Exception:
            pass

        # [SWQ] XML value parsing is done via parse_value which handles
        # XML-specific structures (child elements, text content). The schema
        # only validates the attribute-level structure.
        value = parse_value(xml)
        if value and prop_type is None:
            prop_type = type(value)

        query = schema.query
        ref = schema.ref

        field = None
        if schema.field is not None:
            field = Field(schema.field)

        return Property(
            name=name,
            prop_type=prop_type,
            value=value,
            query=query,
            ref=ref,
            field=field,
        )


class QueryParser(BaseParser):
    pass


# ---------------------------------------------------------------------------
# Module-level parse functions
# ---------------------------------------------------------------------------


def parse_array(el: Element):
    """Parse an ``<array>`` and ``<value>`` elements into a list."""
    arr = list()

    children = el.findall("./value")
    for child in iter(children):
        value = parse_value(child)
        key = child.get("key")
        if key:
            key = key + 0 if is_numeric(key) else str(key).strip()
            arr[key] = value
        else:
            arr.append(value)
    return arr


def parse_map(el: Element):
    """Parse a ``<map>`` and ``<value>`` elements into a dict."""
    _map = dict()

    children = el.findall("./value")
    for child in iter(children):
        value = parse_value(child)
        key = child.get("key")
        if not key:
            raise KeyError(
                f"A map must specify a key on its values. No key found on "
                f"value element: {tostring(child)}"
            )
        key = str(key).strip()
        _map[key] = value
    return _map


def parse_object(el: Element):
    """Parses an ``ObjectDefinition`` from the passed XML element.

    Validates the element structure through the shared schema, then builds
    the ``ObjectDefinition`` with XML-specific property parsing.
    """
    logger.debug(f"Attempting to parse: {el}")
    parser = ObjectDefinitionParser()
    object_definition = parser.parse(el)
    logger.debug(f"Successfully parsed object definition! Result: {object_definition}")
    return object_definition


def parse_properties(el: Element):
    """Parses object definition properties from child ``<property>`` elements."""
    props = dict()
    children = el.findall("./property")
    for child in iter(children):
        prop = parse_property(child)
        props[prop.name] = prop
    return props


def parse_property(el: Element):
    """Parse a ``<property>`` XML element and return a ``Property`` object."""
    parser = PropertyParser()
    prop = parser.parse(el)
    return prop


def parse_query(el: Element):
    """Parse a ``<query>`` XML element and return a ``Query`` object.

    Converts the XML element to a dict via ``xml_query_to_dict``, validates
    through ``QuerySchema``, and builds a ``Query`` instance.

    :param el: The XML ``<query>`` element.
    :return: A ``Query`` instance, or ``None`` if the element is ``None``.
    """
    if el is None:
        return None
    data = xml_query_to_dict(el)
    schema = QuerySchema.model_validate(data)
    return Query(
        name=schema.id,
        statement=schema.statement,
        result_type=schema.type,
    )


def parse_value(el: Element):
    """Interprets the value of a property element.

    XML values require format-specific handling because all attribute values
    are strings from ElementTree, and child elements may contain embedded
    objects, arrays, or maps.
    """
    # If the element has a ``value`` attribute, read and convert it
    value = el.get("value")
    value_type = el.get("type", None)
    if value is not None:
        return ConverterFactory.get_instance().convert(value, value_type, el.attrib)

    # Check for child elements (embedded object, array, map)
    children = list(el)
    if len(children) > 0:
        first_child = children[0]
        if first_child is not None:
            tag = first_child.tag
            if tag == "array":
                return parse_array(first_child)
            if tag == "map":
                return parse_map(first_child)
            elif tag == "object":
                return parse_object(first_child)

    # Fall back to text content
    text = el.text
    if text:
        return ConverterFactory.get_instance().convert(text, value_type, el.attrib)
    return None
