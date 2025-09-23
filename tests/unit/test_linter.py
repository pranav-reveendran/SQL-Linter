"""Tests for main linter."""

import pytest
from sql_linter import SQLLinter
from sql_linter.core.config import Config


class TestSQLLinter:
    """Test main linter functionality."""

    def test_lint_valid_query(self, linter):
        """Test linting a valid query."""
        result = linter.lint("SELECT id, name FROM users WHERE id = 1")
        assert result.passed is True
        assert result.execution_time_ms > 0

    def test_lint_select_star(self, linter):
        """Test linting SELECT *."""
        result = linter.lint("SELECT * FROM users")
        assert result.passed is False  # Warning, but fails
        assert result.warning_count >= 1

    def test_lint_delete_without_where(self, linter):
        """Test linting DELETE without WHERE."""
        result = linter.lint("DELETE FROM users")
        assert result.passed is False
        assert result.error_count >= 1

    def test_lint_invalid_sql(self, linter):
        """Test linting invalid SQL."""
        result = linter.lint("INVALID SQL QUERY")
        assert result.passed is False
        assert any(issue.rule_id == "INVALID_SQL" for issue in result.issues)

    def test_lint_too_long_query(self, linter):
        """Test linting very long query."""
        long_query = "SELECT * FROM users WHERE id = 1" + (" " * 100000)
        result = linter.lint(long_query)
        assert result.passed is False

    def test_lint_with_different_dialect(self):
        """Test linting with different dialects."""
        config = Config()
        config.linter.dialect = "postgres"
        linter = SQLLinter(config)
        result = linter.lint("SELECT * FROM users")
        assert result.dialect == "postgres"

    def test_set_dialect(self, linter):
        """Test changing dialect."""
        linter.set_dialect("mysql")
        assert linter.config.linter.dialect == "mysql"

    def test_metadata_in_result(self, linter):
        """Test that metadata is included in result."""
        result = linter.lint("SELECT id FROM users WHERE active = 1")
        assert "metadata" in result.model_dump()
        assert result.metadata.get("query_type") == "SELECT"

    def test_multiple_issues(self, linter):
        """Test query with multiple issues."""
        result = linter.lint("SELECT * FROM users, orders WHERE users.id = orders.user_id")
        # Should have SELECT * and implicit join issues
        assert len(result.issues) >= 2

    @pytest.mark.parametrize(
        "query,expected_passed",
        [
            ("SELECT id FROM users WHERE id = 1", True),
            ("SELECT * FROM users", False),
            ("DELETE FROM users", False),
            ("UPDATE users SET active = 1", False),
        ],
    )
    def test_various_queries(self, linter, query, expected_passed):
        """Test various queries."""
        result = linter.lint(query)
        assert result.passed == expected_passed
