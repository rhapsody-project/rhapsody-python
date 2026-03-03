from ..models import Query
from .base_populator import BasePopulator


class NoopPopulator(BasePopulator):
    """ """

    def __init__(self, data_sources: list | None = None):
        super().__init__(data_sources=data_sources)

    def query(self, query: Query):
        return None

    def run(self):
        return None

    def save(self):
        return None
