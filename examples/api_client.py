"""Example API client usage."""

import requests
import json

# API base URL
BASE_URL = "http://localhost:8000"


def lint_query(query: str, dialect: str = "generic", enable_ai: bool = True):
    """Lint a SQL query using the API."""
    response = requests.post(
        f"{BASE_URL}/lint",
        json={"query": query, "dialect": dialect, "enable_ai": enable_ai},
    )
    return response.json()


def lint_batch(queries: list):
    """Lint multiple queries."""
    payload = [{"query": q} for q in queries]
    response = requests.post(f"{BASE_URL}/lint/batch", json=payload)
    return response.json()


def get_rules():
    """Get all available rules."""
    response = requests.get(f"{BASE_URL}/rules")
    return response.json()


def get_dialects():
    """Get supported dialects."""
    response = requests.get(f"{BASE_URL}/dialects")
    return response.json()


# Example usage
if __name__ == "__main__":
    # Check API health
    health = requests.get(f"{BASE_URL}/health").json()
    print(f"API Status: {health['status']}")
    print(f"Version: {health['version']}")

    # Lint a query
    print("\n" + "=" * 60)
    print("Linting single query")
    print("=" * 60)

    result = lint_query("SELECT * FROM users WHERE id = 1")
    print(f"Passed: {result['result']['passed']}")
    print(f"Issues: {len(result['result']['issues'])}")

    for issue in result["result"]["issues"]:
        print(f"\n  [{issue['severity'].upper()}] {issue['message']}")

    # Batch linting
    print("\n" + "=" * 60)
    print("Batch linting")
    print("=" * 60)

    queries = [
        "SELECT * FROM users",
        "DELETE FROM logs",
        "SELECT id, name FROM products WHERE active = 1",
    ]

    results = lint_batch(queries)
    for i, result in enumerate(results, 1):
        print(f"\n{i}. {'✓' if result['result']['passed'] else '✗'} - "
              f"{len(result['result']['issues'])} issues")

    # List rules
    print("\n" + "=" * 60)
    print("Available rules")
    print("=" * 60)

    rules = get_rules()
    for rule in rules["rules"][:5]:  # Show first 5
        print(f"- {rule['rule_id']}: {rule['name']} ({rule['severity']})")

    # List dialects
    print("\n" + "=" * 60)
    print("Supported dialects")
    print("=" * 60)

    dialects = get_dialects()
    print(", ".join(dialects["dialects"]))
