"""Shared Pydantic schemas for data fixture file formats.

These schemas validate the raw dict structure that comes from JSON/YAML
parsing, and that the XML parser produces after converting XML elements
to dicts. They define the canonical structure for data fixture files
across all supported formats (XML, JSON, YAML).
"""

from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


class PropertySchema(BaseModel):
    """Schema for a property in a data fixture file.

    A property defines a named value to assign to an object. The value can
    come from several sources:

    - ``value``: a literal value (scalar, embedded object, array, or map)
    - ``ref``: a reference to another object by its ID
    - ``query``: a query statement to look up a previously persisted object

    The ``type`` field is optional. For JSON/YAML, primitive types (int,
    float, bool, str) are inferred from the native Python type. For XML,
    type inference uses ``ConverterFactory.guess_type()``. Explicit ``type``
    is only needed for non-obvious conversions like ``datetime`` or
    ``timestamp``.
    """

    name: str
    value: Optional[Any] = None
    type: Optional[str] = None
    ref: Optional[str] = None
    query: Optional[str] = None
    field: Optional[str] = None

    model_config = ConfigDict(extra="allow")


class ObjectSchema(BaseModel):
    """Schema for an object definition in a data fixture file.

    An object must have either a ``class`` (the fully qualified Python class
    name) or a ``ref`` (a reference to another object). It cannot have both
    ``parent`` and ``ref`` at the same time.
    """

    id: Optional[str] = None
    name: Optional[str] = None
    class_: Optional[str] = Field(None, alias="class")
    ref: Optional[str] = None
    parent: Optional[str] = None
    abstract: bool = False
    transient: bool = False
    properties: list[PropertySchema] = []

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    @model_validator(mode="after")
    def validate_class_or_ref(self) -> ObjectSchema:
        """An object must have either 'class' or 'ref'."""
        if self.class_ is None and self.ref is None:
            raise ValueError("An object must have either 'class' or 'ref' specified.")
        return self

    @model_validator(mode="after")
    def validate_no_parent_and_ref(self) -> ObjectSchema:
        """An object cannot have both 'parent' and 'ref'."""
        if self.parent is not None and self.ref is not None:
            raise ValueError(
                "An object cannot have both 'parent' and 'ref'. "
                "Please use one or the other."
            )
        return self


class QuerySchema(BaseModel):
    """Schema for a query in a data fixture file.

    Queries look up previously persisted objects by a statement and return
    an object of the specified type.
    """

    id: Optional[str] = None
    statement: Optional[str] = None
    type: Optional[str] = None

    model_config = ConfigDict(extra="allow")


class DataFileSchema(BaseModel):
    """Top-level schema for a data fixture file.

    A data fixture file contains a list of objects and an optional list
    of queries.
    """

    objects: list[ObjectSchema] = []
    queries: list[QuerySchema] = []

    model_config = ConfigDict(extra="allow")
