"""Pytest configuration and fixtures for test suite.

This module provides shared fixtures for all tests, including storage reset.
"""

import pytest
from src import storage


@pytest.fixture(autouse=True)
def reset_storage():
    """
    Reset in-memory storage before and after each test.

    This fixture ensures test isolation by clearing the task list
    and resetting the ID counter before each test runs.

    Autouse: Applied automatically to all tests
    """
    # Reset before test
    storage.tasks = []
    storage._next_id = 1

    # Run test
    yield

    # Clean up after test
    storage.tasks = []
    storage._next_id = 1
