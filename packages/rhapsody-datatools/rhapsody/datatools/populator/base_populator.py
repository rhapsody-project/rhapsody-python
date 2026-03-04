import logging
from collections import deque
from typing import Any

from ..cache import Cache
from ..data_source import DataSource
from ..models.query import Query

logger = logging.getLogger("rhapsody.datatools")


class BasePopulator:
    """A base populator class that defines common behavior for all populators."""

    def __init__(self, data_sources: list | None = None) -> None:
        self.batch_size = 50

        #: The collection of data sources that this populator knows about and is
        #: able to prepare and process.
        self.data_sources: list[DataSource] = list()

        #: The cache of instantiated objects. This cache contains all objects
        #: that have been instantiated from ``ObjectDefinitions`` mapped by the
        #: ``id`` on the object definition.
        self.cache = Cache()

        #: A collection of objects that are "in flight", meaning that processing
        #: has already begun on them. Once an object is fully processed (i.e.
        #: resolved), it is removed from the ``in_flight`` map. Only objects
        #: with IDs are added to this map.
        self.in_flight: dict[Any, Any] = dict()

        #: A collection of ``ObjectDefinition`` and ``ObjectDefinition``
        #: instance pairs, indexed by the object definition's ID.
        self.persisted_pairs: dict[Any, Any] = dict()

        #: A queue of ``ObjectDefinition`` and instantiated object pairs waiting
        #: to be saved.
        self.queue: deque[Any] = deque()

        #: Add each data source to the populator, assigning the populator
        #: reference to the data source so there can be bidirectional
        #: communication between the two. [SWQ]
        for data_source in data_sources or []:
            self.add_data_source(data_source)

    @property
    def log(self) -> logging.Logger:
        return logger

    def add_data_source(self, data_source: DataSource) -> None:
        """Add a data source to the list of data sources"""
        data_source.populator = self
        self.data_sources.append(data_source)

    def add_data_sources(self, data_sources: list) -> None:
        """Add multiple data sources to this populator's list of data sources."""
        for data_source in data_sources:
            self.add_data_source(data_source)

    def configure(self) -> None:
        return None

    def lookup(self, obj_id: Any) -> Any:
        """Returns a ``ObjectDefinition`` by its ``obj_id``.

        A ``ObjectDefinition`` is retrieved either from the cache or one of the other
        data sources (if there are more than one). Each data source has an index
        of all identified objects, so it is fairly straight forward to determine
        if a data source contains a particular object and retrieve that object
        if it does.

        :param id: The identifier of the object.
        :returns: The ``ObjectDefinition``, if found; otherwise None.
        """
        #: TODO[#object-flush]: Before returning an object, whether it is in the
        #:         cache or being read proactively from another datasource, if it
        #:         is also in the queue we should be flushed before we return the
        #:         object so that we can properly reference the object
        if obj_id in self.persisted_pairs:
            object_definition, persisted_instance = self.persisted_pairs[obj_id]
            self.log.debug(f"Found object with ID: {object_definition.id}")
            return object_definition

        #: The data sources are empty, there is nothing we can do.
        if not self.data_sources:
            self.log.debug(f"Data sources are empty, aborting lookup for: {obj_id}")
            return None

        for data_source in self.data_sources:
            dsn = repr(data_source)
            self.log.debug(
                f"Looking for object with ID: {obj_id} in data source: {dsn}"
            )
            if not data_source.is_prepared:
                data_source.prepare()

            if data_source.contains(obj_id):
                self.log.debug(
                    f"Found object with name: {obj_id} in data source: {dsn}"
                )
                obj = data_source.find_object(obj_id)
                if obj is None:
                    #: We're not taking anything for granted, if the data source
                    #: claims to have it, but we can't find it then we throw an
                    #: exception because something is clearly not right here. [SWQ]
                    raise TypeError(
                        f"The data source: {dsn} reported that it contained "
                        f"the object: {obj_id} however the populator failed to "
                        "read it."
                    )
                #: TODO: See above todo note #object-flush.
                return obj
        return None

    def mark_as_persisted(
        self, persisted_id: Any, object_definition: Any, persisted_instance: Any
    ) -> None:
        """Marks an instance of an ``ObjectDefinition`` as persisted.

        Updates an the ``persisted_id`` on an ``ObjectDefinition`` and adds the
        paired ``ObjectDefinition`` and instance to the populator's collection
        of persisted pairs.
        """
        self.log.debug(f"Marking {object_definition} as persisted with {persisted_id}")
        if not object_definition.id:
            # Unable to record an object without an id?
            return

        object_definition.persisted_id = persisted_id

        index = object_definition.id
        self.persisted_pairs[index] = (object_definition, persisted_instance)

    def query(self, query: Query) -> Any:
        raise NotImplementedError(
            f"{type(self).__name__} must implement query(query: Query)."
        )

    def run(self) -> None:
        """Runs the populator, preparing and processing all data sources."""
        if not self.data_sources:
            #: Nothing to do.
            return

        for data_source in self.data_sources:
            self.log.info(f"Processing data source: {repr(data_source)}")
            data_source.process()
