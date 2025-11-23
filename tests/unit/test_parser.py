"""Tests for SQL parser."""

import pytest
from sql_linter.parsers.sql_parser import SQLParser


class TestSQLParser:
    """Test SQL parser functionality."""

    def test_parse_valid_query(self):
        """Test parsing a valid query."""
        parser = SQLParser()
        ast = parser.parse("SELECT * FROM users")
        assert ast is not None

    def test_parse_invalid_query(self):
        """Test parsing an invalid query."""
        parser = SQLParser()
        ast = parser.parse("INVALID SQL QUERY")
        assert ast is None

    def test_is_valid(self):
        """Test query validation."""
        parser = SQLParser()
        assert parser.is_valid("SELECT * FROM users") is True
        assert parser.is_valid("INVALID SQL") is False

    def test_get_tables(self):
        """Test table extraction."""
        parser = SQLParser()
        tables = parser.get_tables("SELECT * FROM users JOIN orders ON users.id = orders.user_id")
        assert "users" in tables
        assert "orders" in tables

    def test_get_columns(self):
        """Test column extraction."""
        parser = SQLParser()
        columns = parser.get_columns("SELECT id, name FROM users")
        assert "id" in columns
        assert "name" in columns

    def test_has_select_star(self):
        """Test SELECT * detection."""
        parser = SQLParser()
        assert parser.has_select_star("SELECT * FROM users") is True
        assert parser.has_select_star("SELECT id FROM users") is False

    def test_get_query_type(self):
        """Test query type detection."""
        parser = SQLParser()
        assert parser.get_query_type("SELECT * FROM users") == "SELECT"
        assert parser.get_query_type("INSERT INTO users VALUES (1, 'test')") == "INSERT"
        assert parser.get_query_type("UPDATE users SET name = 'test'") == "UPDATE"
        assert parser.get_query_type("DELETE FROM users") == "DELETE"

    def test_format_sql(self):
        """Test SQL formatting."""
        parser = SQLParser()
        ugly = "select*from users where id=1"
        formatted = parser.format_sql(ugly, pretty=True)
        assert "SELECT" in formatted
        assert "FROM" in formatted

    def test_extract_metadata(self):
        """Test metadata extraction."""
        parser = SQLParser()
        metadata = parser.extract_metadata("SELECT id FROM users WHERE active = 1")
        assert metadata["query_type"] == "SELECT"
        assert metadata["is_valid"] is True
        assert "users" in metadata["tables"]
        assert metadata["has_select_star"] is False

    @pytest.mark.parametrize(
        "dialect,query",
        [
            ("postgres", "SELECT * FROM users"),
            ("mysql", "SELECT * FROM users"),
            ("sqlite", "SELECT * FROM users"),
        ],
    )
    def test_different_dialects(self, dialect, query):
        """Test parsing with different dialects."""
        parser = SQLParser(dialect=dialect)
        assert parser.is_valid(query) is True
