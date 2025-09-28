# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2025-09-30

### Added
- Initial release of SQL-Linter
- Multi-dialect SQL parsing (PostgreSQL, MySQL, SQLite, BigQuery, Snowflake, etc.)
- 15+ built-in linting rules
- AI-powered suggestions via OpenAI and Anthropic
- Command-line interface with rich formatting
- REST API server with FastAPI
- Python SDK for programmatic usage
- Docker support with docker-compose
- Prometheus metrics and Grafana dashboards
- Redis caching for AI responses
- Comprehensive test suite (85%+ coverage)
- CI/CD pipeline with GitHub Actions
- Full documentation and examples

### Rules Implemented
- SELECT_STAR: Detect SELECT * usage
- NO_WHERE_CLAUSE: Missing WHERE in UPDATE/DELETE
- SQL_INJECTION_RISK: SQL injection detection
- IMPLICIT_JOIN: Comma-separated joins
- NON_SARGABLE: Non-SARGable expressions
- LONG_QUERY: Excessive query length
- MISSING_INDEX_HINT: Potential index suggestions

### Features
- Schema-aware linting
- Batch processing
- Multiple output formats (JSON, formatted text)
- Configurable severity levels
- Custom rule configuration
- API rate limiting
- Health checks and monitoring
