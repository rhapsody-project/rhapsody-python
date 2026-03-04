import json
import logging

from ..dict_file_data_source import DictFileDataSource

logger = logging.getLogger("rhapsody.datatools.json")


class JsonDataSource(DictFileDataSource):
    """Data source for JSON files."""

    format_name = "json"

    @property
    def log(self) -> logging.Logger:
        return logger

    def _parse(self) -> dict:
        self.log.info(f"Parsing data source JSON from: {self.file}")
        with open(self.file, "r", encoding="utf-8") as f:
            return json.load(f)  # type: ignore[no-any-return]

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(file={self.file})>"
