"""Integration tests for API server."""

import pytest
from fastapi.testclient import TestClient
from sql_linter.api.server import app

client = TestClient(app)


class TestAPI:
    """Test API endpoints."""

    def test_root_endpoint(self):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data

    def test_health_endpoint(self):
        """Test health check."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    def test_lint_endpoint(self):
        """Test lint endpoint."""
        response = client.post(
            "/lint", json={"query": "SELECT id, name FROM users WHERE id = 1"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "result" in data
        assert data["success"] is True

    def test_lint_select_star(self):
        """Test linting SELECT *."""
        response = client.post("/lint", json={"query": "SELECT * FROM users"})
        assert response.status_code == 200
        data = response.json()
        assert data["result"]["passed"] is False

    def test_lint_with_dialect(self):
        """Test linting with specific dialect."""
        response = client.post(
            "/lint",
            json={"query": "SELECT * FROM users", "dialect": "postgres"},
        )
        assert response.status_code == 200
        assert response.json()["result"]["dialect"] == "postgres"

    def test_lint_batch(self):
        """Test batch linting."""
        queries = [
            {"query": "SELECT * FROM users"},
            {"query": "SELECT id FROM users"},
        ]
        response = client.post("/lint/batch", json=queries)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_lint_batch_limit(self):
        """Test batch size limit."""
        queries = [{"query": "SELECT * FROM users"}] * 101
        response = client.post("/lint/batch", json=queries)
        assert response.status_code == 400

    def test_list_rules(self):
        """Test rules endpoint."""
        response = client.get("/rules")
        assert response.status_code == 200
        data = response.json()
        assert "rules" in data
        assert len(data["rules"]) > 0

    def test_list_dialects(self):
        """Test dialects endpoint."""
        response = client.get("/dialects")
        assert response.status_code == 200
        data = response.json()
        assert "dialects" in data
        assert "postgres" in data["dialects"]

    def test_metrics_endpoint(self):
        """Test Prometheus metrics."""
        response = client.get("/metrics")
        assert response.status_code == 200
        assert "sql_linter" in response.text

    def test_invalid_query(self):
        """Test linting invalid SQL."""
        response = client.post("/lint", json={"query": "INVALID SQL"})
        assert response.status_code == 200
        data = response.json()
        assert data["result"]["passed"] is False

    def test_empty_query(self):
        """Test empty query."""
        response = client.post("/lint", json={"query": ""})
        assert response.status_code == 422  # Validation error

    def test_ai_disabled(self):
        """Test with AI disabled."""
        response = client.post(
            "/lint", json={"query": "SELECT * FROM users", "enable_ai": False}
        )
        assert response.status_code == 200
