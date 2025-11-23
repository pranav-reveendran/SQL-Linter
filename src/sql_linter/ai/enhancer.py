"""AI enhancement for lint issues."""

from typing import List, Optional
from sql_linter.core.models import LintIssue, SchemaInfo
from sql_linter.core.config import AIConfig
from sql_linter.ai.providers import OpenAIProvider, AnthropicProvider, MockProvider


class AIEnhancer:
    """Enhances lint issues with AI-generated suggestions."""

    def __init__(self, config: AIConfig) -> None:
        """
        Initialize AI enhancer.

        Args:
            config: AI configuration
        """
        self.config = config
        self.provider = self._create_provider()

    def _create_provider(self):
        """Create appropriate AI provider based on configuration."""
        if self.config.provider == "openai":
            return OpenAIProvider(api_key=self.config.api_key, model=self.config.model)
        elif self.config.provider == "anthropic":
            return AnthropicProvider(api_key=self.config.api_key, model=self.config.model)
        elif self.config.provider == "mock":
            return MockProvider()
        else:
            raise ValueError(f"Unknown AI provider: {self.config.provider}")

    def enhance_issues(
        self,
        sql: str,
        issues: List[LintIssue],
        schema: Optional[SchemaInfo] = None,
    ) -> List[LintIssue]:
        """
        Enhance lint issues with AI-generated suggestions.

        Args:
            sql: Original SQL query
            issues: List of lint issues
            schema: Optional schema information

        Returns:
            Enhanced list of lint issues
        """
        if not self.config.enabled:
            return issues

        enhanced_issues = []
        for issue in issues:
            # Only enhance high-severity issues to save API costs
            if issue.severity in ["error", "warning"]:
                enhanced_suggestion = self._generate_suggestion(sql, issue, schema)
                if enhanced_suggestion:
                    issue.suggestion = enhanced_suggestion
            enhanced_issues.append(issue)

        return enhanced_issues

    def _generate_suggestion(
        self,
        sql: str,
        issue: LintIssue,
        schema: Optional[SchemaInfo] = None,
    ) -> str:
        """Generate AI suggestion for a specific issue."""
        # Build context for AI
        context_parts = [
            f"SQL Query:\n{sql}\n",
            f"Issue: {issue.message}",
            f"Rule: {issue.rule_id}",
        ]

        if schema:
            context_parts.append(f"Available tables: {', '.join(schema.tables.keys())}")

        if issue.suggestion:
            context_parts.append(f"Initial suggestion: {issue.suggestion}")

        prompt = "\n".join(context_parts)
        prompt += "\n\nProvide a specific, actionable suggestion to fix this issue. Include example SQL if relevant."

        try:
            return self.provider.generate_suggestion(prompt, max_tokens=self.config.max_tokens)
        except Exception as e:
            # Return original suggestion on error
            return issue.suggestion or f"Could not generate AI suggestion: {str(e)}"

    def suggest_optimization(self, sql: str, schema: Optional[SchemaInfo] = None) -> str:
        """
        Generate general optimization suggestions for a query.

        Args:
            sql: SQL query
            schema: Optional schema information

        Returns:
            Optimization suggestions
        """
        context = f"SQL Query:\n{sql}\n\n"

        if schema:
            context += f"Schema:\n"
            for table, columns in schema.tables.items():
                context += f"  {table}: {', '.join(columns)}\n"

        prompt = context + "\nAnalyze this SQL query and suggest optimizations for performance and best practices."

        return self.provider.generate_suggestion(prompt, max_tokens=self.config.max_tokens)
