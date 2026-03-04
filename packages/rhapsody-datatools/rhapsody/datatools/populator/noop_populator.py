from typing import Any

from ..models import Query
from .base_populator import BasePopulator


class NoopPopulator(BasePopulator):
    """ """

    def __init__(self, data_sources: list | None = None) -> None:
        super().__init__(data_sources=data_sources)

    def query(self, query: Query) -> Any:
        return None

    def run(self) -> None:
        return None

    def save(self) -> None:
        return None
