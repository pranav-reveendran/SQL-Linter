"""Base classes for linting rules."""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from sql_linter.core.models import LintIssue, Severity


class Rule(ABC):
    """Base class for all linting rules."""

    def __init__(
        self,
        rule_id: str,
        name: str,
        description: str,
        severity: Severity = Severity.WARNING,
        enabled: bool = True,
    ) -> None:
        """
        Initialize a linting rule.

        Args:
            rule_id: Unique identifier for the rule
            name: Human-readable name
            description: Detailed description of what the rule checks
            severity: Default severity level
            enabled: Whether the rule is enabled by default
        """
        self.rule_id = rule_id
        self.name = name
        self.description = description
        self.severity = severity
        self.enabled = enabled

    @abstractmethod
    def check(self, sql: str, metadata: Dict) -> List[LintIssue]:
        """
        Check SQL query against this rule.

        Args:
            sql: SQL query string
            metadata: Metadata extracted from the query

        Returns:
            List of lint issues found
        """
        pass

    def create_issue(
        self,
        message: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
        sql_snippet: Optional[str] = None,
        suggestion: Optional[str] = None,
        fix: Optional[str] = None,
    ) -> LintIssue:
        """
        Create a lint issue for this rule.

        Args:
            message: Issue message
            line: Line number
            column: Column number
            sql_snippet: Relevant SQL snippet
            suggestion: Suggestion for fixing
            fix: Automatic fix if available

        Returns:
            LintIssue instance
        """
        return LintIssue(
            rule_id=self.rule_id,
            message=message,
            severity=self.severity,
            line=line,
            column=column,
            sql_snippet=sql_snippet,
            suggestion=suggestion,
            fix=fix,
        )


class RuleRegistry:
    """Registry for managing linting rules."""

    def __init__(self) -> None:
        """Initialize the rule registry."""
        self._rules: Dict[str, Rule] = {}

    def register(self, rule: Rule) -> None:
        """
        Register a new rule.

        Args:
            rule: Rule instance to register
        """
        self._rules[rule.rule_id] = rule

    def unregister(self, rule_id: str) -> None:
        """
        Unregister a rule.

        Args:
            rule_id: ID of the rule to unregister
        """
        self._rules.pop(rule_id, None)

    def get(self, rule_id: str) -> Optional[Rule]:
        """
        Get a rule by ID.

        Args:
            rule_id: Rule ID

        Returns:
            Rule instance or None if not found
        """
        return self._rules.get(rule_id)

    def get_all(self) -> List[Rule]:
        """
        Get all registered rules.

        Returns:
            List of all rules
        """
        return list(self._rules.values())

    def get_enabled(self) -> List[Rule]:
        """
        Get all enabled rules.

        Returns:
            List of enabled rules
        """
        return [rule for rule in self._rules.values() if rule.enabled]

    def enable(self, rule_id: str) -> None:
        """
        Enable a rule.

        Args:
            rule_id: Rule ID
        """
        if rule_id in self._rules:
            self._rules[rule_id].enabled = True

    def disable(self, rule_id: str) -> None:
        """
        Disable a rule.

        Args:
            rule_id: Rule ID
        """
        if rule_id in self._rules:
            self._rules[rule_id].enabled = False
