"""Main SQL linting engine."""

import time
from typing import List, Optional
from sql_linter.core.models import LintResult, LintIssue, SchemaInfo
from sql_linter.core.config import Config
from sql_linter.parsers.sql_parser import SQLParser
from sql_linter.rules import registry
from sql_linter.ai.enhancer import AIEnhancer


class SQLLinter:
    """Main linting engine that orchestrates parsing, rule checking, and AI enhancement."""

    def __init__(self, config: Optional[Config] = None) -> None:
        """
        Initialize the SQL linter.

        Args:
            config: Configuration object (uses default if None)
        """
        self.config = config or Config()
        self.parser = SQLParser(dialect=self.config.linter.dialect)
        self.ai_enhancer = AIEnhancer(self.config.ai) if self.config.ai.enabled else None

    def lint(
        self,
        sql: str,
        schema: Optional[SchemaInfo] = None,
        enable_ai: bool = True,
    ) -> LintResult:
        """
        Lint a SQL query.

        Args:
            sql: SQL query string to lint
            schema: Optional schema information for context-aware linting
            enable_ai: Whether to use AI enhancement

        Returns:
            LintResult containing all issues found
        """
        start_time = time.time()

        # Validate query length
        if len(sql) > self.config.linter.max_query_length:
            return LintResult(
                query=sql,
                issues=[
                    LintIssue(
                        rule_id="QUERY_TOO_LONG",
                        message=f"Query exceeds maximum length of {self.config.linter.max_query_length}",
                        severity="error",
                        line=1,
                    )
                ],
                passed=False,
                dialect=self.config.linter.dialect,
                execution_time_ms=0,
                ai_enhanced=False,
            )

        # Extract metadata using parser
        metadata = self.parser.extract_metadata(sql)

        # Check if query is valid
        if not metadata.get("is_valid"):
            return LintResult(
                query=sql,
                issues=[
                    LintIssue(
                        rule_id="INVALID_SQL",
                        message="SQL query is not valid or could not be parsed",
                        severity="error",
                        line=1,
                    )
                ],
                passed=False,
                dialect=self.config.linter.dialect,
                execution_time_ms=(time.time() - start_time) * 1000,
                ai_enhanced=False,
            )

        # Run all enabled rules
        issues: List[LintIssue] = []
        for rule in registry.get_enabled():
            try:
                rule_issues = rule.check(sql, metadata)
                issues.extend(rule_issues)
            except Exception as e:
                # Log error but continue with other rules
                print(f"Error running rule {rule.rule_id}: {e}")

        # Enhance with AI if enabled
        ai_enhanced = False
        if enable_ai and self.ai_enhancer and issues:
            try:
                issues = self.ai_enhancer.enhance_issues(sql, issues, schema)
                ai_enhanced = True
            except Exception as e:
                # Log error but continue with non-AI results
                print(f"Error enhancing with AI: {e}")

        # Calculate execution time
        execution_time = (time.time() - start_time) * 1000

        # Determine if query passed
        passed = not any(issue.severity == "error" for issue in issues)

        return LintResult(
            query=sql,
            issues=issues,
            passed=passed,
            dialect=self.config.linter.dialect,
            execution_time_ms=execution_time,
            ai_enhanced=ai_enhanced,
            metadata=metadata,
        )

    def lint_file(self, file_path: str, **kwargs) -> List[LintResult]:
        """
        Lint all SQL queries in a file.

        Args:
            file_path: Path to file containing SQL queries
            **kwargs: Additional arguments passed to lint()

        Returns:
            List of LintResult for each query
        """
        with open(file_path, "r") as f:
            content = f.read()

        # Simple split by semicolon (could be improved)
        queries = [q.strip() for q in content.split(";") if q.strip()]

        results = []
        for query in queries:
            result = self.lint(query, **kwargs)
            results.append(result)

        return results

    def set_dialect(self, dialect: str) -> None:
        """
        Change the SQL dialect.

        Args:
            dialect: New dialect to use
        """
        self.config.linter.dialect = dialect
        self.parser = SQLParser(dialect=dialect)
