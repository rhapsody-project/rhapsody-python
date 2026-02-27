"""Pytest configuration and fixtures for rhapsody-audit."""

import asyncio
from typing import AsyncGenerator, Generator
from unittest.mock import AsyncMock

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool



@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
def mock_external_service() -> AsyncMock:
    """Mock external service calls."""
    return AsyncMock()


# Test data factories
class TestDataFactory:
    """Factory for creating test data."""
    
    @staticmethod
    def create_test_user_data() -> dict[str, any]:
        """Create test user data."""
        return {
            "email": "test@example.com",
            "username": "testuser",
            "full_name": "Test User",
        }
    
    @staticmethod
    def create_test_item_data() -> dict[str, any]:
        """Create test item data."""
        return {
            "name": "Test Item",
            "description": "A test item for testing",
            "active": True,
        } 