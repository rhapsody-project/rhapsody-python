from typing import Any

from ..models import Query
from .base_populator import BasePopulator


class InMemoryPopulator(BasePopulator):
    """A transient populator that persists objects in memory.

    The ``InMemoryPopulator`` is useful for testing, where you do not want to
    necessarily make changes to a persistent store.
    """

    def __init__(self, data_sources: list | None = None) -> None:
        super().__init__(data_sources=data_sources)

        #: The in-memory storage location of all items that have been persisted.
        self.memory_store: list[Any] = list()

        #: For ``InMemoryPopulators`` we don't really have a query-language,
        #: furthermore if an ``InMemoryPopulator`` is designed to be a drop-in
        #: replacement for other populators in testing, we need to be able to
        #: simulate queries that might be dependent on a particular backend. At
        #: the end of the day, this means that in order to perform a query, we
        #: have to configure a list of known queries with their results ahead of
        #: time, where a map's key is the query statement and the value the
        #: result to be returned. [SWQ]
        self.queries: dict[Any, Any] = dict()

    def query(self, query: Query) -> Any:
        """Returns the result of a query.

        For ``InMemoryPopulators`` we don't really have a query-language,
        furthermore if an ``InMemoryPopulator`` is designed to be a drop-in
        replacement for other populators in testing, we need to be able to
        simulate queries that might be dependent on a particular backend.
        """
        for query_statement, result in self.queries.items():
            if (
                str(query.statement).strip().lower()
                == str(query_statement).strip().lower()
            ):
                return result
        return None

    def save(self) -> None:
        try:
            if len(self.queue) <= 0:
                self.log.debug("Queue is empty. No objects to persist.")
                return

            for obj, instance in iter(self.queue):
                is_persisted = obj.is_persisted
                if not is_persisted:
                    self.memory_store.append(instance)

                    #: For the in-memory store, the ID of the "persisted" object
                    #: is always its index in the array. This prevents
                    #: collisions when taking the identity property, which would
                    #: normally be used to explicitly set the identifier of a
                    #: persisted object, rather than allow auto-generation to
                    #: occur. [SWQ]
                    persisted_id = self.memory_store.index(instance)
                    self.mark_as_persisted(persisted_id, obj, instance)
            self.queue.clear()
        except Exception as err:
            self.log.error(
                f"An error occurred while attempting to save one "
                f"or more documents. {err.__class__} handled, with message: "
                f"{str(err)}"
            )
            raise
