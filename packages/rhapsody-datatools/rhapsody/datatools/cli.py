"""CLI entry points for rhapsody-datatools.

The historical CLI implementation is intentionally deprecated in favor of the
library API (`DataSource` + `Populator` composition).
"""

from __future__ import annotations

import click

DEPRECATION_MESSAGE = (
    "The built-in rhapsody-datatools CLI is deprecated and currently unsupported. "
    "Use the Python API with DataSource and Populator classes instead."
)


@click.group()
def cli() -> None:
    """Rhapsody DataTools command group."""


@cli.command()
def populate() -> None:
    """Deprecated populate command."""
    raise click.ClickException(DEPRECATION_MESSAGE)
