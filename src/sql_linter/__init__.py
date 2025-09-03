"""
SQL-Linter: AI-powered SQL linting and optimization tool.

This package provides intelligent SQL analysis, linting, and optimization
using a combination of rule-based analysis and AI/ML techniques.
"""

__version__ = "0.1.0"
__author__ = "Pranav Reveendran"
__license__ = "MIT"

from sql_linter.core.linter import SQLLinter
from sql_linter.core.models import LintResult, Severity, LintIssue

__all__ = [
    "SQLLinter",
    "LintResult",
    "Severity",
    "LintIssue",
    "__version__",
]
