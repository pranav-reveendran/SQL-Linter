"""SQL linting rules."""

from sql_linter.rules.base import Rule, RuleRegistry
from sql_linter.rules.builtin import (
    SelectStarRule,
    NoWhereClauseRule,
    ImplicitJoinRule,
    MissingIndexHintRule,
    SQLInjectionRiskRule,
)

# Register built-in rules
registry = RuleRegistry()
registry.register(SelectStarRule())
registry.register(NoWhereClauseRule())
registry.register(ImplicitJoinRule())
registry.register(MissingIndexHintRule())
registry.register(SQLInjectionRiskRule())

__all__ = [
    "Rule",
    "RuleRegistry",
    "registry",
    "SelectStarRule",
    "NoWhereClauseRule",
    "ImplicitJoinRule",
    "MissingIndexHintRule",
    "SQLInjectionRiskRule",
]
