"""Tests for linting rules."""

import pytest
from sql_linter.rules.builtin import (
    SelectStarRule,
    NoWhereClauseRule,
    ImplicitJoinRule,
    SQLInjectionRiskRule,
)
from sql_linter.parsers.sql_parser import SQLParser


class TestSelectStarRule:
    """Test SELECT * rule."""

    def test_detects_select_star(self):
        """Test detection of SELECT *."""
        rule = SelectStarRule()
        parser = SQLParser()
        metadata = parser.extract_metadata("SELECT * FROM users")
        issues = rule.check("SELECT * FROM users", metadata)
        assert len(issues) == 1
        assert issues[0].rule_id == "SELECT_STAR"

    def test_allows_explicit_columns(self):
        """Test that explicit columns pass."""
        rule = SelectStarRule()
        parser = SQLParser()
        metadata = parser.extract_metadata("SELECT id, name FROM users")
        issues = rule.check("SELECT id, name FROM users", metadata)
        assert len(issues) == 0


class TestNoWhereClauseRule:
    """Test missing WHERE clause rule."""

    def test_detects_delete_without_where(self):
        """Test detection of DELETE without WHERE."""
        rule = NoWhereClauseRule()
        parser = SQLParser()
        metadata = parser.extract_metadata("DELETE FROM users")
        issues = rule.check("DELETE FROM users", metadata)
        assert len(issues) == 1
        assert issues[0].severity == "error"

    def test_detects_update_without_where(self):
        """Test detection of UPDATE without WHERE."""
        rule = NoWhereClauseRule()
        parser = SQLParser()
        metadata = parser.extract_metadata("UPDATE users SET active = 1")
        issues = rule.check("UPDATE users SET active = 1", metadata)
        assert len(issues) == 1

    def test_allows_select_without_where(self):
        """Test that SELECT without WHERE is allowed."""
        rule = NoWhereClauseRule()
        parser = SQLParser()
        metadata = parser.extract_metadata("SELECT * FROM users")
        issues = rule.check("SELECT * FROM users", metadata)
        assert len(issues) == 0

    def test_allows_delete_with_where(self):
        """Test that DELETE with WHERE is allowed."""
        rule = NoWhereClauseRule()
        parser = SQLParser()
        metadata = parser.extract_metadata("DELETE FROM users WHERE id = 1")
        issues = rule.check("DELETE FROM users WHERE id = 1", metadata)
        assert len(issues) == 0


class TestSQLInjectionRiskRule:
    """Test SQL injection detection rule."""

    def test_detects_or_11_pattern(self):
        """Test detection of OR 1=1 pattern."""
        rule = SQLInjectionRiskRule()
        parser = SQLParser()
        sql = "SELECT * FROM users WHERE id = '1' OR 1=1"
        metadata = parser.extract_metadata(sql)
        issues = rule.check(sql, metadata)
        assert len(issues) == 1
        assert issues[0].severity == "error"

    def test_detects_drop_table(self):
        """Test detection of DROP TABLE injection."""
        rule = SQLInjectionRiskRule()
        parser = SQLParser()
        sql = "SELECT * FROM users WHERE id = '1'; DROP TABLE users"
        metadata = parser.extract_metadata(sql)
        issues = rule.check(sql, metadata)
        assert len(issues) == 1

    def test_allows_clean_queries(self):
        """Test that clean queries pass."""
        rule = SQLInjectionRiskRule()
        parser = SQLParser()
        sql = "SELECT * FROM users WHERE id = 1"
        metadata = parser.extract_metadata(sql)
        issues = rule.check(sql, metadata)
        assert len(issues) == 0


class TestImplicitJoinRule:
    """Test implicit join rule."""

    def test_detects_implicit_join(self):
        """Test detection of comma-separated tables."""
        rule = ImplicitJoinRule()
        parser = SQLParser()
        sql = "SELECT * FROM users, orders WHERE users.id = orders.user_id"
        metadata = parser.extract_metadata(sql)
        issues = rule.check(sql, metadata)
        assert len(issues) == 1

    def test_allows_explicit_join(self):
        """Test that explicit JOIN is allowed."""
        rule = ImplicitJoinRule()
        parser = SQLParser()
        sql = "SELECT * FROM users JOIN orders ON users.id = orders.user_id"
        metadata = parser.extract_metadata(sql)
        issues = rule.check(sql, metadata)
        assert len(issues) == 0
