"""Core data models for SQL linting."""

from enum import Enum
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class Severity(str, Enum):
    """Severity levels for lint issues."""

    ERROR = "error"
    WARNING = "warning"
    INFO = "info"
    HINT = "hint"


class LintIssue(BaseModel):
    """Represents a single linting issue."""

    rule_id: str = Field(..., description="Unique identifier for the rule")
    message: str = Field(..., description="Human-readable description of the issue")
    severity: Severity = Field(..., description="Severity level of the issue")
    line: Optional[int] = Field(None, description="Line number where issue occurs")
    column: Optional[int] = Field(None, description="Column number where issue occurs")
    sql_snippet: Optional[str] = Field(None, description="Relevant SQL snippet")
    suggestion: Optional[str] = Field(None, description="AI-generated or rule-based suggestion")
    fix: Optional[str] = Field(None, description="Automatic fix if available")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "rule_id": "SELECT_STAR",
                "message": "Avoid using SELECT * in production queries",
                "severity": "warning",
                "line": 1,
                "column": 7,
                "sql_snippet": "SELECT * FROM users",
                "suggestion": "Explicitly list the columns you need",
                "fix": "SELECT id, name, email FROM users",
            }
        }


class LintResult(BaseModel):
    """Results from linting a SQL query."""

    query: str = Field(..., description="The original SQL query")
    issues: List[LintIssue] = Field(default_factory=list, description="List of issues found")
    passed: bool = Field(..., description="Whether the query passed linting")
    dialect: str = Field(default="generic", description="SQL dialect used")
    execution_time_ms: float = Field(..., description="Time taken to lint in milliseconds")
    ai_enhanced: bool = Field(default=False, description="Whether AI suggestions were included")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")

    @property
    def error_count(self) -> int:
        """Count of error-level issues."""
        return sum(1 for issue in self.issues if issue.severity == Severity.ERROR)

    @property
    def warning_count(self) -> int:
        """Count of warning-level issues."""
        return sum(1 for issue in self.issues if issue.severity == Severity.WARNING)

    @property
    def info_count(self) -> int:
        """Count of info-level issues."""
        return sum(1 for issue in self.issues if issue.severity == Severity.INFO)

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "query": "SELECT * FROM users WHERE id = 1",
                "issues": [
                    {
                        "rule_id": "SELECT_STAR",
                        "message": "Avoid SELECT *",
                        "severity": "warning",
                        "line": 1,
                    }
                ],
                "passed": False,
                "dialect": "postgres",
                "execution_time_ms": 45.2,
                "ai_enhanced": True,
            }
        }


class SchemaInfo(BaseModel):
    """Database schema information for context-aware linting."""

    tables: Dict[str, List[str]] = Field(
        default_factory=dict, description="Map of table names to column lists"
    )
    indexes: Dict[str, List[str]] = Field(
        default_factory=dict, description="Map of table names to index lists"
    )
    foreign_keys: Dict[str, List[Dict[str, str]]] = Field(
        default_factory=dict, description="Foreign key relationships"
    )
    dialect: str = Field(default="generic", description="Database dialect")


class RuleConfig(BaseModel):
    """Configuration for a linting rule."""

    enabled: bool = Field(default=True, description="Whether the rule is enabled")
    severity: Severity = Field(default=Severity.WARNING, description="Default severity level")
    options: Dict[str, Any] = Field(default_factory=dict, description="Rule-specific options")
