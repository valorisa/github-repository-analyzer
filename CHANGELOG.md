# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned

- GraphQL API v4 support for batch operations
- Interactive mode with rich CLI interface
- Export to Excel format (.xlsx)
- Visualization dashboard with charts

## [0.1.0] - 2026-05-29

### Added

- Initial release of GitHub Repository Analyzer
- Core CLI tool with `gh-stats` command
- GitHub API v3 client with authentication
- Repository statistics fetching (stars, forks, watchers, issues, PRs)
- Activity trends analysis (7d, 30d, 90d, 1y periods)
- JSON export format with full type preservation
- CSV export format for spreadsheet compatibility
- Batch processing from file input (`--repos` flag)
- Rate limit detection and automatic retry logic
- Dry-run mode for request preview without execution
- Verbose logging mode for debugging
- Environment variable configuration (`GITHUB_TOKEN`, `GITHUB_API_URL`)
- Configuration file support (`~/.github-stats.yaml`)
- Comprehensive test suite with pytest
- Pre-commit hooks for code quality (ruff, mypy, bandit)
- Full documentation with bilingual EN/FR README
- GitHub Actions CI/CD pipeline
- Dependabot configuration for dependency updates

### Features

- Zero-configuration setup for quick start
- Secure token management via environment variables
- GitHub Enterprise Server support
- 100% type-checked with mypy strict mode
- 95%+ test coverage

### Documentation

- Installation and quick start guide
- Comprehensive CLI options reference
- Architecture overview with Mermaid diagram
- Troubleshooting guide with common errors
- Development setup instructions
- Contributing guidelines
- Security policy

[Unreleased]: https://github.com/valorisa/github-repository-analyzer/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/valorisa/github-repository-analyzer/releases/tag/v0.1.0
