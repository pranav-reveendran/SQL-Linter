# Contributing to SQL-Linter

Thank you for your interest in contributing to SQL-Linter! This document provides guidelines and instructions for contributing.

## Code of Conduct

Be respectful, inclusive, and professional. We're building a welcoming community.

## Getting Started

1. **Fork the repository**
2. **Clone your fork**
   ```bash
   git clone https://github.com/YOUR_USERNAME/SQL-Linter.git
   cd SQL-Linter
   ```

3. **Set up development environment**
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements-dev.txt
   pip install -e .
   pre-commit install
   ```

## Development Workflow

1. **Create a branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**
   - Write code
   - Add tests
   - Update documentation

3. **Run tests**
   ```bash
   pytest
   ```

4. **Check code quality**
   ```bash
   black src/ tests/
   ruff check src/ tests/
   mypy src/
   ```

5. **Commit your changes**
   ```bash
   git add .
   git commit -m "feat: add new feature"
   ```

6. **Push and create PR**
   ```bash
   git push origin feature/your-feature-name
   ```

## Commit Message Guidelines

Follow conventional commits:

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `test:` Test additions/changes
- `refactor:` Code refactoring
- `perf:` Performance improvements
- `chore:` Maintenance tasks

Examples:
```
feat: add support for Oracle dialect
fix: resolve SQL injection detection false positives
docs: update API documentation
test: add tests for schema-aware linting
```

## Testing Guidelines

- Write tests for all new features
- Maintain >80% code coverage
- Include unit, integration, and e2e tests where appropriate

## Pull Request Process

1. Update README.md if needed
2. Update CHANGELOG.md
3. Ensure all tests pass
4. Request review from maintainers

## Adding New Rules

To add a new linting rule:

1. Create rule class in `src/sql_linter/rules/builtin.py`:
   ```python
   class MyNewRule(Rule):
       def __init__(self):
           super().__init__(
               rule_id="MY_RULE",
               name="My Rule Name",
               description="What this rule checks",
               severity=Severity.WARNING,
           )

       def check(self, sql: str, metadata: Dict) -> List[LintIssue]:
           # Implement checking logic
           pass
   ```

2. Register in `src/sql_linter/rules/__init__.py`
3. Add tests in `tests/unit/test_rules.py`
4. Document in `docs/rules.md`

## Questions?

Open an issue or discussion on GitHub!
