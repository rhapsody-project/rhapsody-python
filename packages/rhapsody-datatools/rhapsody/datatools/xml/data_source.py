import logging
import xml.etree.ElementTree as ElementTree
from typing import Any

from ..data_source import FileDataSource
from ..models import ObjectDefinition, Property, Query
from .parser import (
    parse_object,
    parse_query,
)

logger = logging.getLogger("rhapsody.datatools.xml")


class XmlDataSource(FileDataSource):
    @property
    def log(self) -> logging.Logger:
        return logger

    def __init__(self, file: Any = None) -> None:
        super().__init__(file=file)

        #: The parsed <tt>XML</tt>.
        self.xml: ElementTree.Element | None = None

        #: The list of elements that have been processed.
        self.processed_elements: list[Any] = list()

        #: The list of elements that we failed to process.
        self.failed_elements: list[Any] = list()

        #: Any errors that occur when loading the XML file are moved into this
        #: error string.
        self._loadFileErrorStr = None

    def get_reference(self, key: str) -> ObjectDefinition:
        """Resolve a reference to an identified object.

        Using the passed ``key``, attempt to resolve a reference to an object
        in the data source. If a data source contains the ``key`` in its index
        find the object and return it. If the data source does not contain the
        object reference, the data source should fall back to looking up the
        object in the populator from other associated data sources.

        :param key: The key identifying the object to look up.
        :return: The ``ObjectDefinition`` resolved or ``None``.
        """
        ref = None

        #: Look for the object first within this data sources.
        if self.contains(key):
            ref = self.find_object(key)
            if ref is not None:
                return ref
        return super().get_object_definition_reference(key)

    def handle(self) -> None:
        """Resolves all of the root-level ``<object>`` and ``<query>`` elements."""
        assert self.xml is not None
        queries = self.xml.findall("./query")
        self.log.debug(
            f"Processing queries. Found {len(queries)} queries in: {self.file}"
        )
        for query_el in queries:
            query = parse_query(query_el)
            if query is not None:
                self.query(query)

        objs = self.xml.findall("./object")
        self.log.debug(f"Processing objects. Found {len(objs)} objects in: {self.file}")
        for obj_el in objs:
            parsed_obj_def = parse_object(obj_el)
            resolved_obj = self.resolve_object_definition(parsed_obj_def)
            if parsed_obj_def.id:
                self.cache(parsed_obj_def.id, resolved_obj)
            if parsed_obj_def.name:
                self.cache(parsed_obj_def.name, resolved_obj)
            self.queue(parsed_obj_def, resolved_obj)
            self.populator.save()

    def prepare(self) -> None:
        self.log.info("Preparing data source.")
        if self.xml is not None:
            self.log.warning(
                f"The XML for data source: {repr(self)} was already set, skipping prepare."
            )
            return

        self.xml = self._parse()

        objs = self.xml.findall(".//object")
        self.log.debug(f"Found {len(objs)} objects in file.")

        #: Catalogue every object that has an id attribute. This is important,
        #: because we use the index of found objects to help resolve object
        #: references. [SWQ]
        objs = self.xml.findall(".//object[@id]")
        self.log.debug(f"Found {len(objs)} objects with IDs to index.")
        for obj in objs:
            attr = obj.get("id")
            obj_id = str(attr).strip().lower()
            if self.contains(obj_id):
                raise RuntimeError(
                    f"Duplicate objects detected in file: {self.file} with ID: {obj_id}"
                )
            self.index(obj_id)

        #: Also index objects by name, so that references like
        #: ``ref="user-cobara"`` resolve correctly. [SWQ]
        objs = self.xml.findall(".//object[@name]")
        self.log.debug(f"Found {len(objs)} objects with names to index.")
        for obj in objs:
            attr = obj.get("name")
            obj_name = str(attr).strip().lower()
            if not self.contains(obj_name):
                self.index(obj_name)

        self.is_prepared = True

    def find_object(self, id: Any) -> ObjectDefinition | None:
        """Find an object by id or name."""
        assert self.xml is not None
        results = self.xml.findall(f'object[@id = "{id}"]')
        if isinstance(results, list) and len(results) >= 1:
            return parse_object(results[0])

        #: Fall back to searching by name attribute. [SWQ]
        results = self.xml.findall(f'object[@name = "{id}"]')
        if isinstance(results, list) and len(results) >= 1:
            return parse_object(results[0])
        return None

    def resolve_property_query(self, property: Property) -> Any:
        statement = property.query
        if statement is not None:
            if not property.prop_type:
                raise RuntimeError(
                    f"Error parsing query property: {property}. "
                    "Query properties require a type to be specified."
                )
            #: TODO: Get projection from property and assign projection to query?
            query = Query(
                name=None,
                statement=statement,
                result_type=property.prop_type,
            )
            return self.resolve_query(query)
        return None

    def _parse(self) -> ElementTree.Element:
        """Parses the data source's raw file into XML for further processing."""
        self.log.info(f"Parsing data source XML from: {self.file}")
        xml = ElementTree.parse(self.file)
        return xml.getroot()

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(file={self.file})>"
