"""
Backend implementations for the Rhapsody Signal framework.

This package provides different backend implementations for event dispatching,
allowing for flexibility in how events are processed and delivered.
"""

from .backend_interface import BackendInterface
from .in_process_backend import InProcessBackend

__all__ = [
    "BackendInterface",
    "InProcessBackend",
]
