import logging
import os
from typing import Any

from .models import ObjectDefinition, Property, Query
from .util import extract_object_properties

logger = logging.getLogger("rhapsody.datatools")


def _inherit_properties(child: object, parent: object) -> object:
    parent_props = extract_object_properties(parent)

    for prop_name, prop_value in parent_props.items():
        setattr(child, prop_name, prop_value)
    return child


def _object_context(object_definition: ObjectDefinition) -> str:
    """Return a stable, human-readable object context for logs/errors."""
    object_id = object_definition.id or "<none>"
    object_name = object_definition.name or "<none>"
    try:
        obj_type = object_definition.get_type()
    except Exception:
        obj_type = None
    object_class = getattr(obj_type, "__name__", str(obj_type))
    return f"id={object_id}, name={object_name}, class={object_class}"


def _property_context(prop: Property) -> str:
    """Return a stable, human-readable property context for logs/errors."""
    return f"name={prop.name}, ref={prop.ref}, query={prop.query}"


class DataSource:
    """ """

    class GenericObject:
        """ """

    SCALAR = ["int", "string", "boolean"]

    def __init__(self) -> None:
        self._log: logging.Logger | None = None

        #: An index of object identifiers. The object identifier index is
        #: compiled at the time a data source is prepared.
        self.known_object_ids: list = []

        #: The populator reference, by default ``None``. This should be set
        #: whenever the data source is assigned to a populator.
        self.populator: Any = None

        #: Whether the data source has been prepared or not.
        self.is_prepared = False

    @property
    def log(self) -> logging.Logger:
        return logger

    def cache(self, key: str, obj: object) -> None:
        """Adds an object to the populator's cache."""
        if isinstance(obj, ObjectDefinition):
            raise TypeError(
                "Please insert only instantiated objects into the cache, not their ObjectDefinitions."
            )
        self.populator.cache.add(key, obj)

    def contains(self, key: str) -> bool:
        """Checks to see if a data source has an object with the ``key``.

        Returns ``True`` if the data source has an object with the given key;
        otherwise returns ``False``.
        """
        _key = str(key).lower().strip()
        return _key in self.known_object_ids

    def find_object(self, id: Any) -> Any:
        """Find an object among the data source's records."""
        raise RuntimeError(
            "Did you implement the DataSource.find_object() "
            "method? The DataSource base class does not implement the "
            "`find_object` method."
        )

    def get(self, key: Any) -> Any:
        """Returns an object from the cache."""
        return self.populator.cache.get(key)

    def get_object_definition_reference(self, obj_id: Any) -> ObjectDefinition:
        """Resolve a reference to an ``ObjectDefinition`` by its ID.

        This method attempts to resolve the reference to an ``ObjectDefinition``
        by looking for it in the populator that the data source is attached to.
        It does this by calling the populator's ``lookup`` method and passing
        the ``obj_id``. If an ``ObjectDefinition`` cannot be found, a
        ``TypeError`` is raised.

        :param obj_id: The id that identifies the object we're searching for.
        :return: The ``ObjectDefinition``.
        """
        #: Look for the object within other data sources attached to the same
        #: populator.
        ref = self.populator.lookup(obj_id)
        if ref is None:
            self.log.debug(
                f"Unable to find a object by reference: {obj_id} Please check "
                "your data sources. If the object has already been persisted "
                "by another populator use the 'query' attribute instead of "
                "'ref'."
            )
            raise TypeError(
                f"Unable to find reference: {obj_id}. Does this object exist in your included data sources?"
            )
        return ref  # type: ignore[no-any-return]

    def handle(self) -> None:
        raise RuntimeError(
            "Did you implement the DataSource.handle() method? "
            "The DataSource base class does nothing in its handle method."
        )

    def index(self, object_id: Any) -> None:
        self.known_object_ids.append(object_id)

    def is_cached(self, key: str) -> bool:
        return bool(self.populator.cache.has(key))

    def is_in_flight(self, key: str) -> bool:
        return key in self.populator.in_flight

    def prepare(self) -> None:
        self.is_prepared = True

    def process(self) -> None:
        self.prepare()
        self.handle()

    def queue(self, object_definition: ObjectDefinition, instance: object) -> None:
        """Add an object definition and instance pair to the data source populator's queue."""
        pair = (object_definition, instance)

        self.log.info(f"Queuing object pair for persistence: {repr(pair)}")
        self.populator.queue.append(pair)

    def resolve_object_definition(
        self, object_definition: ObjectDefinition, force_resolve: bool = False
    ) -> object:
        """Resolves an ``ObjectDefinition`` to an instance of the object that it defines."""
        self.log.debug(f"Attempting to resolve object for: {object_definition}.")
        context = _object_context(object_definition)

        #: If the resolved object instance is cached and we're not forcing the
        #: object definition to be resolved again, we should just return
        #: whatever is in the cache. Check both id and name. [SWQ]
        if not force_resolve:
            if object_definition.id and self.is_cached(object_definition.id):
                return self.get(object_definition.id)
            if object_definition.name and self.is_cached(object_definition.name):
                return self.get(object_definition.name)

        #: If the object definition is a reference definition, resolve the
        #: reference immediately. This avoids trying to instantiate a type for
        #: definitions that intentionally only specify ``ref``.
        if object_definition.ref is not None:
            return self.resolve_reference(object_definition.ref)

        #: The type of the object.
        #:
        #: Unless an ``ObjectDefinition`` is abstract, it must have a type in
        #: order to be resolved. If an ``ObjectDefinition`` does not specify
        #: a type and is also abstract, the object type is simply ``object``.
        #: This will allow us to resolve an abstract reference and, in the event
        #: that it is the parent of another ``ObjectDefinition``, inherit the
        #: properties set on it. [SWQ]
        obj_type = object_definition.get_type()
        if not obj_type and object_definition.is_abstract:
            obj_type = DataSource.GenericObject

        if not obj_type:
            raise TypeError(
                "Unable to resolve object definition: "
                f"{object_definition} to object. Cannot instantiate object "
                f"with type: {obj_type}"
            )

        #: Instantiate the object for the given type, resolve the object
        #: definition's properties, and then apply those properties to the
        #: instance of the object. The result is an instance of an object that
        #: can be added to the queue for persistence.
        instance = obj_type()

        try:
            #: TODO: Add object to the processing cache?
            if object_definition.id:
                self.populator.in_flight[object_definition.id] = instance
            if object_definition.name:
                self.populator.in_flight[object_definition.name] = instance

            #: Object definitions can inherit properties from their parents. If an
            #: object definition is the child of another object definition, i.e. the
            #: ``parent_ref`` property is not None, then the properties of the
            #: parent should e resolved much the same as the locally defined
            #: properties. [SWQ]
            if object_definition.has_parent():
                parent = self.resolve_reference(object_definition.parent_ref)
                instance = _inherit_properties(instance, parent)

            properties = self.resolve_property_values(object_definition)
            for prop_name, prop_value in properties.items():
                try:
                    setattr(instance, prop_name, prop_value)
                except Exception as exc:
                    message = (
                        "Failed to apply resolved property to object instance. "
                        f"object=({context}), property='{prop_name}', "
                        f"value_type={type(prop_value).__name__}. "
                        "Confirm the property exists and accepts this value."
                    )
                    self.log.error(message)
                    raise RuntimeError(message) from exc

            if object_definition.id:
                self.cache(object_definition.id, instance)
            if object_definition.name:
                self.cache(object_definition.name, instance)
            return instance
        finally:
            if object_definition.id:
                self.populator.in_flight.pop(object_definition.id, None)
            if object_definition.name:
                self.populator.in_flight.pop(object_definition.name, None)

    def resolve_property_value(self, property: Property) -> Any:
        """Resolves the value of a ``Property`` definition."""
        value = None

        if property.has_query():
            value = self.resolve_property_query(property)
        elif property.ref is not None:
            value = self.resolve_reference(property.ref)
        else:
            value = self._resolve_runtime_value(property.value)

        if property.has_field():
            try:
                value = property.field.resolve(value)
            except Exception as exc:
                message = (
                    "Failed to resolve field accessor on property value. "
                    f"property=({_property_context(property)}), field='{property.field.name}'."
                )
                self.log.error(message)
                raise RuntimeError(message) from exc

        return value

    def resolve_property_query(self, property: Property) -> Any:
        """Resolve a query-based property and return its query result."""
        statement = property.query
        if statement is None:
            return None
        if not property.prop_type:
            raise RuntimeError(
                f"Error parsing query property: {property}. "
                "Query properties require a type to be specified."
            )
        query = Query(name=None, statement=statement, result_type=property.prop_type)
        return self.resolve_query(query)

    def _resolve_runtime_value(self, value: Any) -> Any:
        """Recursively resolve runtime values nested in containers."""
        if isinstance(value, ObjectDefinition):
            return self.resolve_object_definition(value)
        if isinstance(value, Query):
            return self.resolve_query(value)
        if isinstance(value, list):
            return [self._resolve_runtime_value(item) for item in value]
        if isinstance(value, dict):
            return {
                key: self._resolve_runtime_value(item_value)
                for key, item_value in value.items()
            }
        return value

    def resolve_property_values(self, object_definition: ObjectDefinition) -> dict:
        """ """
        object_properties = object_definition.properties
        context = _object_context(object_definition)
        self.log.debug(
            f"Processing {len(object_properties)} properties for: {object_definition}."
        )

        resolved_properties = dict()
        for prop_name, property in object_properties.items():
            self.log.debug(f"Resolving property '{prop_name}' for object ({context}).")
            try:
                resolved_properties[prop_name] = self.resolve_property_value(property)
            except Exception as exc:
                message = (
                    "Failed to resolve property value. "
                    f"object=({context}), property='{prop_name}'. "
                    "Check refs/queries/value typing for this property."
                )
                self.log.error(message)
                raise RuntimeError(message) from exc
        return resolved_properties

    def resolve_query(self, query: Query) -> Any:
        result = self.populator.query(query)
        if result is None:
            raise TypeError(
                f"Unable to find object: {query.result_type} using query: {query.statement}"
            )
        if query.name:
            self.cache(query.name, result)
        return result

    def query(self, query: Query) -> Any:
        """Execute a query and cache named results."""
        return self.resolve_query(query)

    def resolve_reference(self, reference: Any) -> Any:
        if self.is_in_flight(reference):
            return self.populator.in_flight[reference]
        object_definition = self.get_object_definition_reference(reference)
        return self.resolve_object_definition(object_definition)


class FileDataSource(DataSource):
    def __init__(self, file: Any = None) -> None:
        super().__init__()
        #: The file containing the data to be read, and transformed into objects,
        #: by the populator.
        if file is None or not os.path.isfile(file):
            raise RuntimeError(f"The file: {file} is not a valid file.")
        self.file = file
        self._log = logging.Logger(type(self).__qualname__)


class InMemoryDataSource(DataSource):
    def __init__(self) -> None:
        super().__init__()

        #: The collection of objects, in-memory, that are present on this data
        #: source.
        self.data: list[ObjectDefinition] = list()

    def add(self, object_definition: ObjectDefinition) -> None:
        """Adds an object definition, ``object_definition``, to the data source.

        If the record has an identifier and it is not already indexed in the
        list of known object identifiers, this method will also index it.
        """
        obj_id = object_definition.id
        if (obj_id is not None) and (not self.contains(obj_id)):
            self.index(obj_id)
        obj_name = object_definition.name
        if (obj_name is not None) and (not self.contains(obj_name)):
            self.index(obj_name)
        self.data.append(object_definition)

    def find_object(self, obj_id: Any) -> ObjectDefinition | None:
        """Find an object among the data source's records.

        This is the simplest implementation of the ``find_object`` method. Data
        sources that extend this one may modify this behaviour to perform
        searches relevant to their functionality, e.g. a file-based data source
        might search one or more files for the object, whereas a
        database-derived data source might perform a query on a table.
        """
        for obj in self.data:
            if obj.id == obj_id:
                return obj
        # Fall back to searching by name. [SWQ]
        for obj in self.data:
            if obj.name == obj_id:
                return obj
        return None

    def get_object_definition_reference(self, obj_id: Any) -> ObjectDefinition:
        if self.contains(obj_id):
            ref = self.find_object(obj_id)
            if ref is not None:
                return ref
        return super().get_object_definition_reference(obj_id)

    def handle(self) -> None:
        for obj in self.data:
            resolved_obj = self.resolve_object_definition(obj)
            self.queue(obj, resolved_obj)
            self.populator.save()


class NoOpDataSource(DataSource):
    def prepare(self) -> None:
        pass

    def handle(self) -> None:
        pass
