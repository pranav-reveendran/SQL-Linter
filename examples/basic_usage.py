"""Basic usage examples for SQL Linter."""

from sql_linter import SQLLinter
from sql_linter.core.config import Config

# Example 1: Basic linting
print("=" * 60)
print("Example 1: Basic SQL Linting")
print("=" * 60)

linter = SQLLinter()
result = linter.lint("SELECT * FROM users WHERE id = 1")

print(f"Query: {result.query}")
print(f"Passed: {result.passed}")
print(f"Errors: {result.error_count}, Warnings: {result.warning_count}")
print(f"Execution time: {result.execution_time_ms:.2f}ms")

for issue in result.issues:
    print(f"\n  [{issue.severity.value.upper()}] {issue.message}")
    if issue.suggestion:
        print(f"  Suggestion: {issue.suggestion}")

# Example 2: Linting with different dialect
print("\n" + "=" * 60)
print("Example 2: PostgreSQL Dialect")
print("=" * 60)

config = Config()
config.linter.dialect = "postgres"
linter_pg = SQLLinter(config)

result = linter_pg.lint("""
    SELECT u.id, u.name, COUNT(o.id) as order_count
    FROM users u
    LEFT JOIN orders o ON u.id = o.user_id
    GROUP BY u.id, u.name
    ORDER BY order_count DESC
""")

print(f"Passed: {result.passed}")
print(f"Issues found: {len(result.issues)}")

# Example 3: Detecting dangerous queries
print("\n" + "=" * 60)
print("Example 3: Detecting Dangerous Queries")
print("=" * 60)

dangerous_queries = [
    "DELETE FROM users",  # No WHERE clause
    "UPDATE users SET active = 1",  # No WHERE clause
    "SELECT * FROM users WHERE id = '1' OR '1'='1'",  # SQL injection
]

for query in dangerous_queries:
    result = linter.lint(query)
    print(f"\nQuery: {query[:50]}...")
    print(f"Passed: {result.passed}")
    print(f"Error count: {result.error_count}")
    if result.issues:
        print(f"First issue: {result.issues[0].message}")

# Example 4: Batch linting from file
print("\n" + "=" * 60)
print("Example 4: Multiple Query Analysis")
print("=" * 60)

queries = [
    "SELECT id, name FROM users WHERE active = 1",
    "SELECT * FROM products",
    "DELETE FROM logs WHERE created_at < NOW() - INTERVAL '30 days'",
]

for i, query in enumerate(queries, 1):
    result = linter.lint(query)
    print(f"\n{i}. {query[:50]}...")
    print(f"   Status: {'✓ PASS' if result.passed else '✗ FAIL'}")
    print(f"   Issues: {len(result.issues)}")

# Example 5: Custom configuration
print("\n" + "=" * 60)
print("Example 5: Custom Configuration")
print("=" * 60)

config = Config()
config.linter.dialect = "mysql"
config.ai.enabled = False  # Disable AI for faster linting
linter_custom = SQLLinter(config)

result = linter_custom.lint("SELECT id FROM users WHERE email LIKE '%@example.com'")
print(f"Dialect: {result.dialect}")
print(f"AI Enhanced: {result.ai_enhanced}")
print(f"Issues: {len(result.issues)}")
