"""Pytest configuration and fixtures."""

import pytest
from sql_linter import SQLLinter
from sql_linter.core.config import Config, AIConfig


@pytest.fixture
def config():
    """Create a test configuration."""
    cfg = Config()
    cfg.ai.enabled = False  # Disable AI for most tests
    return cfg


@pytest.fixture
def linter(config):
    """Create a SQL linter instance."""
    return SQLLinter(config)


@pytest.fixture
def ai_config():
    """Create AI configuration for testing."""
    return AIConfig(provider="mock", enabled=True)


@pytest.fixture
def sample_queries():
    """Sample SQL queries for testing."""
    return {
        "select_star": "SELECT * FROM users",
        "valid_select": "SELECT id, name FROM users WHERE id = 1",
        "delete_no_where": "DELETE FROM users",
        "update_no_where": "UPDATE users SET active = 1",
        "implicit_join": "SELECT * FROM users, orders WHERE users.id = orders.user_id",
        "sql_injection": "SELECT * FROM users WHERE id = '1' OR '1'='1'",
        "complex_join": """
            SELECT u.id, u.name, o.total
            FROM users u
            LEFT JOIN orders o ON u.id = o.user_id
            WHERE u.active = 1
            ORDER BY o.total DESC
        """,
    }
