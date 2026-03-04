import os

import pytest

from ..data_source import FileDataSource
from ..populator import NoopPopulator

EMPTY_FILE = "test/empty"


def get_resource(file: str) -> str:
    """Returns the path to  the resource file.

    :param file: The name of the file.
    :return: the real path of the resource.
    """
    resources_dir = os.path.abspath(os.path.dirname(__file__) + "/../../resources")
    return os.path.realpath(os.path.join(resources_dir, file))


@pytest.fixture
def noop_populator() -> NoopPopulator:
    return NoopPopulator()


@pytest.fixture
def valid_file() -> str:
    return get_resource(EMPTY_FILE)


def test_new_data_source_with_valid_file(
    valid_file: str, noop_populator: NoopPopulator
) -> None:
    data_source = FileDataSource(file=valid_file)

    assert data_source.file == valid_file
    assert data_source.populator == None
    assert data_source.is_prepared == False


@pytest.mark.parametrize("invalid_file", [None, "some/nonexistant/path"])
def test_new_data_source_with_invalid_file(invalid_file: str | None) -> None:
    with pytest.raises(RuntimeError):
        FileDataSource(file=invalid_file)
