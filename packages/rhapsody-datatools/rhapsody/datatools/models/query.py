from typing import Any, Optional


class Query:
    """A data object query.

    Queries look up and create a reference to a data object with the given name.

      <query name="user-swquinn" statement="{ 'username': 'swquinn' }" type="my.models.UserModel" />

    """

    def __init__(
        self, name: Any, statement: Optional[str] = None, result_type: Any = None
    ) -> None:
        self.name = name

        #: The query operation to run; if a property references an element that
        #: was previously loaded into the data storage container, you may
        #: specify a lookup query to retrieve that object.
        self._statement = statement

        #: The result type of the queried object.
        self._type = result_type

    @property
    def statement(self) -> Optional[str]:
        return self._statement

    @property
    def result_type(self) -> Any:
        return self._type

    def has_name(self) -> bool:
        return self.name is not None
