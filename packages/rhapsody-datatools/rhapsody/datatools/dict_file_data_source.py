"""Shared file data source implementation for dict-based formats.

YAML and JSON both parse into Python dict/list structures and use the same
parsing/resolution pipeline. This base class centralizes all common behavior
for those formats.
"""

from __future__ import annotations

from typing import Any

from .data_source import FileDataSource
from .dict_parser import parse_object, parse_query
from .models import ObjectDefinition


class DictFileDataSource(FileDataSource):
    """Common data-source behavior for JSON/YAML-backed fixture files."""

    format_name = "dict"

    def __init__(self, file: Any = None) -> None:
        super().__init__(file=file)
        self.data: dict | None = None

    def get_reference(self, key: str) -> ObjectDefinition:
        """Resolve a reference to an identified object."""
        if self.contains(key):
            ref = self.find_object(key)
            if ref is not None:
                return ref
        return super().get_object_definition_reference(key)

    def handle(self) -> None:
        """Resolve all root-level objects and queries."""
        assert self.data is not None
        queries = self.data.get("queries", [])
        self.log.debug(
            f"Processing queries. Found {len(queries)} queries in: {self.file}"
        )
        for query_data in queries:
            query = parse_query(query_data)
            if query is not None:
                self.query(query)

        objects = self.data.get("objects", [])
        self.log.debug(
            f"Processing objects. Found {len(objects)} objects in: {self.file}"
        )
        for obj_data in objects:
            parsed_obj_def = parse_object(obj_data)
            resolved_obj = self.resolve_object_definition(parsed_obj_def)
            if parsed_obj_def.id:
                self.cache(parsed_obj_def.id, resolved_obj)
            if parsed_obj_def.name:
                self.cache(parsed_obj_def.name, resolved_obj)
            self.queue(parsed_obj_def, resolved_obj)
            self.populator.save()

    def prepare(self) -> None:
        """Parse the file and index all objects by ID/name."""
        self.log.info("Preparing data source.")
        if self.data is not None:
            self.log.warning(
                f"The {self.format_name.upper()} for data source: {repr(self)} "
                "was already set, skipping prepare."
            )
            return

        self.data = self._parse()
        assert self.data is not None

        objects = self.data.get("objects", [])
        self.log.debug(f"Found {len(objects)} objects in file.")

        objects_with_ids = [obj for obj in objects if "id" in obj]
        self.log.debug(f"Found {len(objects_with_ids)} objects with IDs to index.")
        for obj in objects_with_ids:
            obj_id = str(obj["id"]).strip().lower()
            if self.contains(obj_id):
                raise RuntimeError(
                    f"Duplicate objects detected in file: {self.file} with ID: {obj_id}"
                )
            self.index(obj_id)

        objects_with_names = [obj for obj in objects if "name" in obj]
        self.log.debug(f"Found {len(objects_with_names)} objects with names to index.")
        for obj in objects_with_names:
            obj_name = str(obj["name"]).strip().lower()
            if not self.contains(obj_name):
                self.index(obj_name)

        self.is_prepared = True

    def find_object(self, id: str) -> ObjectDefinition | None:
        """Find an object definition by its ID or name in parsed data."""
        needle = str(id).strip().lower()
        assert self.data is not None
        objects = self.data.get("objects", [])
        for obj_data in objects:
            obj_id = obj_data.get("id")
            if obj_id is not None and str(obj_id).strip().lower() == needle:
                return parse_object(obj_data)

        for obj_data in objects:
            obj_name = obj_data.get("name")
            if obj_name is not None and str(obj_name).strip().lower() == needle:
                return parse_object(obj_data)
        return None

    def _parse(self) -> dict:
        raise NotImplementedError(
            f"{type(self).__name__} must implement _parse() for {self.format_name}."
        )
