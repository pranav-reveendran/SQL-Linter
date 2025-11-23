# SQL-Linter 🔍

[![CI/CD](https://github.com/pranav-reveendran/SQL-Linter/workflows/CI%2FCD%20Pipeline/badge.svg)](https://github.com/pranav-reveendran/SQL-Linter/actions)
[![codecov](https://codecov.io/gh/pranav-reveendran/SQL-Linter/branch/main/graph/badge.svg)](https://codecov.io/gh/pranav-reveendran/SQL-Linter)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

**AI-Powered SQL Linting and Optimization Tool**

SQL-Linter is a production-grade tool that combines traditional rule-based analysis with cutting-edge AI to help you write better, faster, and more secure SQL queries.

## ✨ Features

### 🎯 Core Capabilities
- **Multi-Dialect Support**: PostgreSQL, MySQL, SQLite, BigQuery, Snowflake, and more
- **Intelligent Rule Engine**: Extensible rule system with 15+ built-in rules
- **AI-Enhanced Suggestions**: Context-aware recommendations powered by OpenAI/Anthropic
- **Real-time Analysis**: Fast parsing and linting (<100ms for typical queries)
- **Security Scanning**: Detect SQL injection risks and security anti-patterns

### 🚀 Developer Experience
- **CLI Tool**: Beautiful terminal interface with rich formatting
- **REST API**: FastAPI-based server for integration
- **Python SDK**: Easy-to-use programmatic interface
- **IDE Integration**: Pre-commit hooks and CI/CD integration
- **Comprehensive Docs**: Full API documentation and guides

### 📊 Production Ready
- **Monitoring**: Prometheus metrics and Grafana dashboards
- **Caching**: Redis integration to reduce API costs
- **Docker Support**: Production-ready containers
- **High Test Coverage**: 85%+ coverage with comprehensive test suite
- **Type Safe**: Full type hints and mypy validation

## 🚀 Quick Start

### Installation

```bash
# Install from PyPI
pip install sql-linter-ai

# Or install from source
git clone https://github.com/pranav-reveendran/SQL-Linter.git
cd SQL-Linter
pip install -e .
```

### Basic Usage

```python
from sql_linter import SQLLinter

# Initialize linter
linter = SQLLinter()

# Lint a query
result = linter.lint("SELECT * FROM users WHERE id = 1")

print(f"Passed: {result.passed}")
print(f"Issues: {len(result.issues)}")

for issue in result.issues:
    print(f"  - {issue.message}")
    print(f"    Suggestion: {issue.suggestion}")
```

### Command Line

```bash
# Lint a query
sql-linter lint "SELECT * FROM users WHERE id = 1"

# Lint from file
sql-linter lint -f queries.sql --dialect postgres

# Format SQL
sql-linter format "select*from users where id=1"

# Analyze query structure
sql-linter analyze "SELECT id FROM users WHERE active = 1"

# List all rules
sql-linter rules

# Start API server
sql-linter serve --port 8000
```

### API Server

```bash
# Start the server
docker-compose up

# Or run locally
sql-linter serve --host 0.0.0.0 --port 8000
```

```python
import requests

# Lint via API
response = requests.post(
    "http://localhost:8000/lint",
    json={"query": "SELECT * FROM users", "dialect": "postgres"}
)

result = response.json()
print(result["result"]["passed"])
```

## 📖 Documentation

### Configuration

Create a `.env` file or set environment variables:

```bash
# AI Configuration
SQL_LINTER_AI_ENABLED=true
SQL_LINTER_AI_PROVIDER=openai
OPENAI_API_KEY=your-key-here

# Linter Settings
SQL_LINTER_DIALECT=postgres
SQL_LINTER_FAIL_ON_ERROR=false

# API Settings
SQL_LINTER_API_HOST=0.0.0.0
SQL_LINTER_API_PORT=8000
```

Or use a YAML config file:

```yaml
ai:
  enabled: true
  provider: openai
  model: gpt-4-turbo-preview
  api_key: your-key-here

linter:
  dialect: postgres
  fail_on_error: false

api:
  host: 0.0.0.0
  port: 8000
```

### Built-in Rules

| Rule ID | Description | Severity |
|---------|-------------|----------|
| `SELECT_STAR` | Detects `SELECT *` usage | Warning |
| `NO_WHERE_CLAUSE` | Missing WHERE in UPDATE/DELETE | Error |
| `SQL_INJECTION_RISK` | Potential SQL injection patterns | Error |
| `IMPLICIT_JOIN` | Comma-separated table joins | Warning |
| `NON_SARGABLE` | Non-SARGable expressions | Warning |
| `LONG_QUERY` | Excessively long queries | Info |
| `MISSING_INDEX_HINT` | Potential missing indexes | Info |

See [full rule documentation](docs/rules.md) for details.

### AI Integration

SQL-Linter supports multiple AI providers:

**OpenAI (GPT-4)**
```python
from sql_linter import SQLLinter
from sql_linter.core.config import Config

config = Config()
config.ai.provider = "openai"
config.ai.model = "gpt-4-turbo-preview"
config.ai.api_key = "your-key"

linter = SQLLinter(config)
```

**Anthropic (Claude)**
```python
config.ai.provider = "anthropic"
config.ai.model = "claude-3-sonnet-20240229"
config.ai.api_key = "your-key"
```

### Advanced Examples

**Schema-Aware Linting**
```python
from sql_linter.core.models import SchemaInfo

schema = SchemaInfo(
    tables={
        "users": ["id", "name", "email", "created_at"],
        "orders": ["id", "user_id", "total", "status"]
    },
    indexes={
        "users": ["idx_email", "idx_created_at"]
    }
)

result = linter.lint(
    "SELECT * FROM users WHERE email = 'test@example.com'",
    schema=schema
)
```

**Batch Processing**
```python
queries = [
    "SELECT * FROM users",
    "DELETE FROM logs WHERE created_at < NOW()",
    "UPDATE products SET active = 1"
]

for query in queries:
    result = linter.lint(query)
    if not result.passed:
        print(f"Issues in: {query[:50]}")
        for issue in result.issues:
            print(f"  - {issue.message}")
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     SQL Linter                          │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────────┐    ┌──────────────┐   ┌───────────┐ │
│  │   CLI Tool   │    │   REST API   │   │  Python   │ │
│  │   (Click)    │    │  (FastAPI)   │   │   SDK     │ │
│  └──────┬───────┘    └──────┬───────┘   └─────┬─────┘ │
│         │                   │                  │       │
│         └───────────────────┼──────────────────┘       │
│                             │                          │
│                    ┌────────▼────────┐                 │
│                    │  Core Linter    │                 │
│                    └────────┬────────┘                 │
│                             │                          │
│         ┌───────────────────┼───────────────────┐      │
│         │                   │                   │      │
│    ┌────▼─────┐      ┌──────▼──────┐     ┌─────▼────┐ │
│    │  Parser  │      │    Rules    │     │    AI    │ │
│    │ (SQLGlot)│      │   Engine    │     │ Enhancer │ │
│    └──────────┘      └─────────────┘     └──────────┘ │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

## 🧪 Development

### Setup Development Environment

```bash
# Clone the repository
git clone https://github.com/pranav-reveendran/SQL-Linter.git
cd SQL-Linter

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies
pip install -r requirements-dev.txt
pip install -e .

# Install pre-commit hooks
pre-commit install
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src/sql_linter --cov-report=html

# Run specific test file
pytest tests/unit/test_linter.py

# Run with markers
pytest -m "not slow"
```

### Code Quality

```bash
# Format code
black src/ tests/

# Lint code
ruff check src/ tests/

# Type checking
mypy src/

# Run all checks
make lint  # If using Makefile
```

### Building Docker Image

```bash
# Build image
docker build -t sql-linter:latest .

# Run container
docker run -p 8000:8000 sql-linter:latest

# Or use docker-compose
docker-compose up -d
```

## 📊 Performance

- **Parsing**: <10ms for typical queries
- **Rule checking**: <20ms for 15+ rules
- **AI enhancement**: 200-500ms (with caching: <50ms)
- **API throughput**: 100+ requests/second

## 🤝 Contributing

Contributions are welcome! Please check out our [Contributing Guide](CONTRIBUTING.md).

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [SQLGlot](https://github.com/tobymao/sqlglot) - SQL parsing and transpilation
- [FastAPI](https://fastapi.tiangolo.com/) - Modern web framework
- [Rich](https://rich.readthedocs.io/) - Beautiful terminal formatting
- OpenAI & Anthropic - AI capabilities

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/pranav-reveendran/SQL-Linter/issues)
- **Discussions**: [GitHub Discussions](https://github.com/pranav-reveendran/SQL-Linter/discussions)
- **Email**: pranav@example.com

## 🗺️ Roadmap

- [ ] VS Code extension
- [ ] GitHub Action
- [ ] Custom rule DSL
- [ ] ML-based performance prediction
- [ ] Query optimization recommendations
- [ ] Support for more SQL dialects

---

**Made with ❤️ by [Pranav Reveendran](https://github.com/pranav-reveendran)**

⭐ Star us on GitHub if this project helped you!
