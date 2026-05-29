# Contributing to GitHub Repository Analyzer

Thank you for considering contributing to GitHub Repository Analyzer! This document provides guidelines and instructions for contributing to this project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup](#development-setup)
- [Coding Standards](#coding-standards)
- [Commit Message Guidelines](#commit-message-guidelines)
- [Pull Request Process](#pull-request-process)
- [Testing Requirements](#testing-requirements)

---

## Code of Conduct

This project adheres to the [Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md). By participating, you are expected to uphold this code.

---

## How Can I Contribute?

### Reporting Bugs

- Use the [bug report template](.github/ISSUE_TEMPLATE/bug_report.md)
- Search existing issues to avoid duplicates
- Include Python version, OS, and GitHub API response details
- Provide minimal reproduction steps

### Suggesting Features

- Use the [feature request template](.github/ISSUE_TEMPLATE/feature_request.md)
- Explain the problem you're trying to solve
- Describe your proposed solution with examples
- Consider API rate limit implications

### Contributing Code

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feat/your-feature`
3. **Make your changes** following our coding standards
4. **Write tests** for new functionality
5. **Run the test suite**: `make test`
6. **Commit with conventional commits**: `git commit -m 'feat: add new metric'`
7. **Push to your fork**: `git push origin feat/your-feature`
8. **Open a Pull Request**

---

## Development Setup

### Prerequisites

- Python 3.10, 3.11, or 3.12
- Git 2.30+
- make (for automation scripts)
- GitHub personal access token

### Initial Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/github-repository-analyzer.git
cd github-repository-analyzer

# Add upstream remote
git remote add upstream https://github.com/valorisa/github-repository-analyzer.git

# Create virtual environment
make venv

# Activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install development dependencies
make install-dev

# Install pre-commit hooks
pre-commit install

# Verify setup
make test
```

### Development Workflow

```bash
# Create feature branch
git checkout -b feat/my-feature

# Make changes...

# Run linter
make lint

# Run type checker
make typecheck

# Run tests
make test

# Check coverage
make coverage
```

---

## Coding Standards

### Python Style

- **Linter**: ruff (configured in `pyproject.toml`)
- **Type hints**: Required for all functions and methods
- **Docstrings**: Google style for public APIs
- **Line length**: 100 characters maximum
- **Imports**: Sorted with `isort` (handled by ruff)

### Example Function

```python
def fetch_repository_stats(
    owner: str,
    repo: str,
    token: str | None = None
) -> dict[str, int | str]:
    """Fetch basic repository statistics from GitHub API.
    
    Args:
        owner: Repository owner username or organization
        repo: Repository name
        token: Optional GitHub personal access token
        
    Returns:
        Dictionary containing stars, forks, watchers, and open issues
        
    Raises:
        AuthenticationError: If token is invalid
        RateLimitError: If API rate limit is exceeded
        RepositoryNotFoundError: If repository doesn't exist
    """
    # Implementation...
```

### Type Checking

All code must pass `mypy` in strict mode:

```bash
# Check types
make typecheck

# Expected output: Success: no issues found
```

### Security Standards

- Never commit tokens or sensitive data
- Use environment variables for secrets
- Run `bandit` security checks: `make security`
- Validate all user inputs
- Use HTTPS for all external connections

---

## Commit Message Guidelines

We follow [Conventional Commits](https://www.conventionalcommits.org/) specification.

### Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- **feat**: New feature or metric
- **fix**: Bug fix
- **docs**: Documentation changes only
- **style**: Code formatting (no logic changes)
- **refactor**: Code restructuring without behavior change
- **test**: Adding or updating tests
- **chore**: Maintenance tasks, dependency updates
- **perf**: Performance improvements

### Scopes

- `cli` - Command-line interface changes
- `api` - GitHub API client changes
- `export` - Output format changes (JSON/CSV)
- `docs` - Documentation updates
- `tests` - Test suite changes
- `ci` - CI/CD pipeline changes

### Examples

```text
feat(api): add support for GraphQL API v4

Implement GraphQL queries for batch repository fetching, reducing
API calls from N to 1 for multiple repos.

Closes #42
```

```text
fix(cli): handle rate limit reset correctly

Previously, the tool would crash when rate limit was exceeded.
Now it waits for reset time and retries automatically.

Fixes #56
```

```text
docs(readme): add troubleshooting section for 401 errors

Users frequently encounter authentication issues. This section
provides step-by-step debugging instructions.
```

---

## Pull Request Process

### Before Submitting

1. **Update documentation** if you changed public APIs
2. **Add tests** for new functionality (minimum 90% coverage)
3. **Run full test suite**: `make test`
4. **Check linting**: `make lint`
5. **Verify types**: `make typecheck`
6. **Update CHANGELOG.md** under `[Unreleased]` section

### PR Title

Use conventional commit format:

```
feat(api): add batch repository fetching
```

### PR Description

Use the [pull request template](.github/PULL_REQUEST_TEMPLATE.md). Include:

- **Description**: What does this PR do?
- **Motivation**: Why is this change needed?
- **Testing**: How did you test this?
- **Screenshots**: If UI/output changes
- **Breaking changes**: If applicable

### Review Process

1. **Automated checks** must pass (CI/CD pipeline)
2. **Code review** by at least one maintainer
3. **Address feedback** with additional commits
4. **Squash and merge** after approval

---

## Testing Requirements

### Test Coverage

- Minimum 90% coverage for new code
- 100% coverage for critical paths (API client, authentication)
- Tests must pass on Python 3.10, 3.11, and 3.12

### Writing Tests

```python
# tests/test_api.py
import pytest
from github_stats.api import GitHubClient

def test_fetch_repo_stats_success(mock_github_api):
    """Test successful repository statistics fetch."""
    client = GitHubClient(token="test_token")
    stats = client.fetch_repo_stats("octocat", "Hello-World")
    
    assert stats["stars"] > 0
    assert "forks" in stats
    assert isinstance(stats["watchers"], int)

def test_fetch_repo_stats_not_found(mock_github_api):
    """Test handling of non-existent repository."""
    client = GitHubClient(token="test_token")
    
    with pytest.raises(RepositoryNotFoundError):
        client.fetch_repo_stats("nonexistent", "repo")
```

### Running Tests

```bash
# Run all tests
make test

# Run specific test file
pytest tests/test_api.py -v

# Run with coverage report
make coverage

# Run tests for specific Python version
tox -e py310
```

### Test Organization

- `tests/test_cli.py` - Command-line interface tests
- `tests/test_api.py` - GitHub API client tests
- `tests/test_export.py` - Export format tests (JSON/CSV)
- `tests/test_integration.py` - End-to-end integration tests
- `tests/conftest.py` - Shared fixtures and mocks

---

## Additional Resources

- [GitHub API Documentation](https://docs.github.com/en/rest)
- [Conventional Commits](https://www.conventionalcommits.org/)
- [Python Type Hints](https://docs.python.org/3/library/typing.html)
- [pytest Documentation](https://docs.pytest.org/)

---

## Questions?

- **General questions**: Open a [discussion](https://github.com/valorisa/github-repository-analyzer/discussions)
- **Bug reports**: Use the [bug report template](https://github.com/valorisa/github-repository-analyzer/issues/new?template=bug_report.md)
- **Feature requests**: Use the [feature request template](https://github.com/valorisa/github-repository-analyzer/issues/new?template=feature_request.md)

---

Thank you for contributing! 🎉
