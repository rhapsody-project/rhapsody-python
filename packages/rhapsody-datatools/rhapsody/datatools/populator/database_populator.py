from abc import ABC as AbstractBaseClass
from abc import abstractmethod
from typing import Any

from ..models import Query
from .base_populator import BasePopulator


class DatabaseAdapter(AbstractBaseClass):
    """A populator's interface to a database.

    The ``DatabaseAdapter`` class provides common functionality that the
    ``DatabasePopulator`` can rely on when populating records into a
    database. This includes adding persistable instances to a session,
    committing the session, flushing those objects to the persistent store,
    and query records from the store.

    A ``DatabaseAdapter`` is abstract, and its methods must be implemented.
    """

    @abstractmethod
    def add(self, instance: Any) -> None:
        pass

    @abstractmethod
    def flush(self) -> None:
        pass

    @abstractmethod
    def query(self, query: Query) -> Any:
        pass

    def save(self, instance: Any, and_flush: bool = True) -> None:
        self.add(instance)
        if and_flush:
            self.flush()


class DatabasePopulator(BasePopulator):
    """ """

    def __init__(
        self,
        adapter: DatabaseAdapter,
        batch_size: int = 1,
        data_sources: list | None = None,
    ) -> None:
        super().__init__(data_sources=data_sources)
        self.adapter = adapter
        self.batch_size = batch_size
        self.configure()

    def finalize(self) -> None:
        self.adapter.flush()

    def query(self, query: Query) -> Any:
        """Queries the database and returns the result.

        A ``DatabasePopulator`` uses its configured ``DatabaseAdapter`` to
        perform a query and returns the result.
        """
        return self.adapter.query(query)

    def run(self) -> None:
        self.log.info(f"Starting populator: {repr(self)}")
        super().run()
        self.finalize()

    def save(self) -> None:
        if len(self.queue) <= 0:
            self.log.debug("Queue is empty. No objects to persist.")
            return

        try:
            self.log.info("Saving queued objects for persistence")
            #: begin transaction
            for obj, instance in iter(self.queue):
                is_persisted = obj.is_persisted
                if not is_persisted:
                    self.adapter.add(instance)
                    self.adapter.flush()

                    persisted_id = instance.id
                    self.mark_as_persisted(persisted_id, obj, instance)
            self.queue.clear()
        except Exception as err:
            self.log.error(
                "An error occurred while attempting to save one or "
                f"more documents. {err.__class__} handled, "
                f"with message: {str(err)}"
            )
            raise
