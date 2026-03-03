import logging

import yaml

from ..dict_file_data_source import DictFileDataSource

logger = logging.getLogger("rhapsody.datatools.yaml")


class YamlDataSource(DictFileDataSource):
    """Data source for YAML files."""

    format_name = "yaml"

    @property
    def log(self):
        return logger

    def _parse(self):
        self.log.info(f"Parsing data source YAML from: {self.file}")
        with open(self.file, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(file={self.file})>"
