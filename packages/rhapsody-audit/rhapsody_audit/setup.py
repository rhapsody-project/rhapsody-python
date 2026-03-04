"""Setup configuration for Rhapsody Audit."""

import os
from typing import List

#: Setup files for data initialization
SETUP_FILES: list[str] = [
    # Add audit-specific data files here if needed
]


def get_data_sources() -> List[str]:
    """Get list of data source file paths."""
    data_sources = []

    module_path = os.path.dirname(__file__)
    for file_path in SETUP_FILES:
        joined_path = os.path.join(module_path, file_path)
        resolved_path = os.path.abspath(joined_path)
        data_sources.append(resolved_path)

    return data_sources


def get_resource_path(resource_name: str) -> str:
    """Get absolute path to a resource file."""
    module_path = os.path.dirname(__file__)
    resource_path = os.path.join(module_path, "resources", resource_name)
    return os.path.abspath(resource_path)


def get_data_path(data_name: str) -> str:
    """Get absolute path to a data file."""
    module_path = os.path.dirname(__file__)
    data_path = os.path.join(module_path, "resources", "data", data_name)
    return os.path.abspath(data_path)
