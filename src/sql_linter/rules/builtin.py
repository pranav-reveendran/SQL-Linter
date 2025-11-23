"""Built-in linting rules."""

from typing import List, Dict
from sql_linter.rules.base import Rule
from sql_linter.core.models import LintIssue, Severity


class SelectStarRule(Rule):
    """Rule to detect SELECT * usage."""

    def __init__(self) -> None:
        super().__init__(
            rule_id="SELECT_STAR",
            name="Avoid SELECT *",
            description="SELECT * can cause performance issues and maintenance problems",
            severity=Severity.WARNING,
        )

    def check(self, sql: str, metadata: Dict) -> List[LintIssue]:
        """Check for SELECT * usage."""
        issues = []
        if metadata.get("has_select_star"):
            issues.append(
                self.create_issue(
                    message="Avoid using SELECT * in production queries",
                    sql_snippet=sql[:100],
                    suggestion=(
                        "Explicitly list the columns you need. This improves performance, "
                        "reduces network overhead, and makes your code more maintainable."
                    ),
                )
            )
        return issues


class NoWhereClauseRule(Rule):
    """Rule to detect UPDATE/DELETE without WHERE clause."""

    def __init__(self) -> None:
        super().__init__(
            rule_id="NO_WHERE_CLAUSE",
            name="Missing WHERE clause",
            description="UPDATE/DELETE without WHERE can affect all rows",
            severity=Severity.ERROR,
        )

    def check(self, sql: str, metadata: Dict) -> List[LintIssue]:
        """Check for missing WHERE clause."""
        issues = []
        query_type = metadata.get("query_type")

        if query_type in ["UPDATE", "DELETE"]:
            where_conditions = metadata.get("where_conditions", [])
            if not where_conditions:
                issues.append(
                    self.create_issue(
                        message=f"{query_type} statement without WHERE clause will affect all rows",
                        sql_snippet=sql[:100],
                        suggestion=(
                            "Add a WHERE clause to limit which rows are affected. "
                            "If you intend to affect all rows, add WHERE 1=1 to make it explicit."
                        ),
                    )
                )
        return issues


class ImplicitJoinRule(Rule):
    """Rule to detect implicit JOINs (comma-separated tables)."""

    def __init__(self) -> None:
        super().__init__(
            rule_id="IMPLICIT_JOIN",
            name="Avoid implicit JOINs",
            description="Use explicit JOIN syntax for better readability",
            severity=Severity.WARNING,
        )

    def check(self, sql: str, metadata: Dict) -> List[LintIssue]:
        """Check for implicit joins."""
        issues = []
        tables = metadata.get("tables", [])
        joins = metadata.get("joins", [])

        # If multiple tables but no explicit joins, likely using implicit join
        if len(tables) > 1 and len(joins) == 0:
            # Check if it's a comma-separated FROM clause
            if "," in sql.upper().split("FROM")[1].split("WHERE")[0] if "FROM" in sql.upper() else "":
                issues.append(
                    self.create_issue(
                        message="Implicit JOIN detected (comma-separated tables)",
                        sql_snippet=sql[:100],
                        suggestion=(
                            "Use explicit JOIN syntax (INNER JOIN, LEFT JOIN, etc.) "
                            "for better readability and to avoid accidental cross joins."
                        ),
                    )
                )
        return issues


class MissingIndexHintRule(Rule):
    """Rule to suggest potential index usage."""

    def __init__(self) -> None:
        super().__init__(
            rule_id="MISSING_INDEX_HINT",
            name="Potential missing index",
            description="Query may benefit from an index",
            severity=Severity.INFO,
        )

    def check(self, sql: str, metadata: Dict) -> List[LintIssue]:
        """Check for queries that might need indexes."""
        issues = []
        where_conditions = metadata.get("where_conditions", [])

        # Simple heuristic: if there are WHERE conditions, suggest considering indexes
        if where_conditions and metadata.get("query_type") == "SELECT":
            issues.append(
                self.create_issue(
                    message="Consider adding indexes on columns used in WHERE clause",
                    sql_snippet=sql[:100],
                    suggestion=(
                        "Review your WHERE clause conditions and ensure appropriate "
                        "indexes exist on frequently queried columns."
                    ),
                )
            )
        return issues


class SQLInjectionRiskRule(Rule):
    """Rule to detect potential SQL injection vulnerabilities."""

    def __init__(self) -> None:
        super().__init__(
            rule_id="SQL_INJECTION_RISK",
            name="Potential SQL injection risk",
            description="Query may be vulnerable to SQL injection",
            severity=Severity.ERROR,
        )

    def check(self, sql: str, metadata: Dict) -> List[LintIssue]:
        """Check for SQL injection patterns."""
        issues = []

        # Look for common SQL injection patterns
        dangerous_patterns = [
            ("' OR '1'='1", "Classic SQL injection pattern detected"),
            ("' OR 1=1", "SQL injection pattern detected"),
            ("'; DROP TABLE", "SQL injection attempt to drop tables"),
            ("'; DELETE FROM", "SQL injection attempt to delete data"),
            ("UNION SELECT", "Potential SQL injection using UNION"),
        ]

        for pattern, message in dangerous_patterns:
            if pattern.upper() in sql.upper():
                issues.append(
                    self.create_issue(
                        message=message,
                        sql_snippet=sql[:100],
                        suggestion=(
                            "Use parameterized queries or prepared statements. "
                            "Never concatenate user input directly into SQL queries."
                        ),
                    )
                )
                break  # Report only first match

        return issues


class LongQueryRule(Rule):
    """Rule to detect overly long queries."""

    def __init__(self) -> None:
        super().__init__(
            rule_id="LONG_QUERY",
            name="Query too long",
            description="Query exceeds recommended length",
            severity=Severity.INFO,
        )

    def check(self, sql: str, metadata: Dict) -> List[LintIssue]:
        """Check for long queries."""
        issues = []
        if len(sql) > 5000:
            issues.append(
                self.create_issue(
                    message=f"Query is very long ({len(sql)} characters)",
                    suggestion=(
                        "Consider breaking this into multiple queries or using views/CTEs "
                        "for better maintainability."
                    ),
                )
            )
        return issues


class NonSargableRule(Rule):
    """Rule to detect non-SARGable queries."""

    def __init__(self) -> None:
        super().__init__(
            rule_id="NON_SARGABLE",
            name="Non-SARGable expression",
            description="Query contains expressions that prevent index usage",
            severity=Severity.WARNING,
        )

    def check(self, sql: str, metadata: Dict) -> List[LintIssue]:
        """Check for non-SARGable patterns."""
        issues = []

        # Common non-SARGable patterns
        patterns = [
            ("LIKE '%", "Leading wildcard in LIKE prevents index usage"),
            ("WHERE YEAR(", "Function on column in WHERE prevents index usage"),
            ("WHERE MONTH(", "Function on column in WHERE prevents index usage"),
            ("WHERE UPPER(", "Function on column in WHERE prevents index usage"),
            ("WHERE LOWER(", "Function on column in WHERE prevents index usage"),
        ]

        for pattern, message in patterns:
            if pattern.upper() in sql.upper():
                issues.append(
                    self.create_issue(
                        message=message,
                        sql_snippet=sql[:100],
                        suggestion=(
                            "Restructure the query to avoid functions on columns in WHERE clause. "
                            "Consider using computed columns or different query structure."
                        ),
                    )
                )

        return issues
