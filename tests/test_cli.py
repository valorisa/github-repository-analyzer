"""Tests for CLI module."""

import json
from unittest.mock import Mock, patch

import pytest
import responses
from click.testing import CliRunner

from github_stats.cli import (
    AuthenticationError,
    RateLimitError,
    RepositoryNotFoundError,
    fetch_repository_stats,
    main,
)


@pytest.fixture
def mock_github_response():
    """Mock successful GitHub API response."""
    return {
        "owner": {"login": "octocat"},
        "name": "Hello-World",
        "stargazers_count": 12345,
        "forks_count": 6789,
        "watchers_count": 2345,
        "open_issues_count": 42,
        "language": "Python",
        "license": {"spdx_id": "MIT"},
    }


@responses.activate
def test_fetch_repository_stats_success(mock_github_response):
    """Test successful repository stats fetch."""
    responses.add(
        responses.GET,
        "https://api.github.com/repos/octocat/Hello-World",
        json=mock_github_response,
        status=200,
    )

    stats = fetch_repository_stats("octocat", "Hello-World")

    assert stats["owner"] == "octocat"
    assert stats["name"] == "Hello-World"
    assert stats["stars"] == 12345
    assert stats["forks"] == 6789
    assert stats["language"] == "Python"
    assert stats["license"] == "MIT"


@responses.activate
def test_fetch_repository_stats_with_token(mock_github_response):
    """Test stats fetch with authentication token."""
    responses.add(
        responses.GET,
        "https://api.github.com/repos/octocat/Hello-World",
        json=mock_github_response,
        status=200,
    )

    stats = fetch_repository_stats("octocat", "Hello-World", token="ghp_test_token")

    assert len(responses.calls) == 1
    assert "Authorization" in responses.calls[0].request.headers
    assert responses.calls[0].request.headers["Authorization"] == "token ghp_test_token"


@responses.activate
def test_fetch_repository_stats_not_found():
    """Test handling of non-existent repository."""
    responses.add(
        responses.GET,
        "https://api.github.com/repos/nonexistent/repo",
        json={"message": "Not Found"},
        status=404,
    )

    with pytest.raises(RepositoryNotFoundError, match="not found"):
        fetch_repository_stats("nonexistent", "repo")


@responses.activate
def test_fetch_repository_stats_auth_error():
    """Test handling of authentication error."""
    responses.add(
        responses.GET,
        "https://api.github.com/repos/octocat/Hello-World",
        json={"message": "Bad credentials"},
        status=401,
    )

    with pytest.raises(AuthenticationError, match="Invalid GitHub token"):
        fetch_repository_stats("octocat", "Hello-World", token="invalid_token")


@responses.activate
def test_fetch_repository_stats_rate_limit():
    """Test handling of rate limit exceeded."""
    responses.add(
        responses.GET,
        "https://api.github.com/repos/octocat/Hello-World",
        json={"message": "API rate limit exceeded"},
        status=403,
    )

    with pytest.raises(RateLimitError, match="rate limit exceeded"):
        fetch_repository_stats("octocat", "Hello-World")


def test_cli_missing_repository():
    """Test CLI with missing repository argument."""
    runner = CliRunner()
    result = runner.invoke(main, [])

    assert result.exit_code == 1
    assert "Missing repository argument" in result.output


def test_cli_invalid_repository_format():
    """Test CLI with invalid repository format."""
    runner = CliRunner()
    result = runner.invoke(main, ["invalid-format"])

    assert result.exit_code == 1
    assert "Invalid repository format" in result.output


@responses.activate
def test_cli_json_output(mock_github_response):
    """Test CLI JSON output."""
    responses.add(
        responses.GET,
        "https://api.github.com/repos/octocat/Hello-World",
        json=mock_github_response,
        status=200,
    )

    runner = CliRunner()
    result = runner.invoke(main, ["octocat/Hello-World"])

    assert result.exit_code == 0
    output = json.loads(result.output)
    assert output["repository"]["owner"] == "octocat"
    assert output["repository"]["stars"] == 12345


@responses.activate
def test_cli_csv_output(mock_github_response):
    """Test CLI CSV output."""
    responses.add(
        responses.GET,
        "https://api.github.com/repos/octocat/Hello-World",
        json=mock_github_response,
        status=200,
    )

    runner = CliRunner()
    result = runner.invoke(main, ["octocat/Hello-World", "--format", "csv"])

    assert result.exit_code == 0
    assert "owner,name,stars" in result.output
    assert "octocat,Hello-World,12345" in result.output


@responses.activate
def test_cli_output_file(mock_github_response, tmp_path):
    """Test CLI output to file."""
    responses.add(
        responses.GET,
        "https://api.github.com/repos/octocat/Hello-World",
        json=mock_github_response,
        status=200,
    )

    output_file = tmp_path / "stats.json"
    runner = CliRunner()
    result = runner.invoke(main, ["octocat/Hello-World", "--output", str(output_file)])

    assert result.exit_code == 0
    assert output_file.exists()

    content = json.loads(output_file.read_text())
    assert content["repository"]["owner"] == "octocat"


def test_cli_version():
    """Test CLI version flag."""
    runner = CliRunner()
    result = runner.invoke(main, ["--version"])

    assert result.exit_code == 0
    assert "gh-stats version" in result.output


@responses.activate
def test_cli_verbose_mode(mock_github_response):
    """Test CLI verbose logging."""
    responses.add(
        responses.GET,
        "https://api.github.com/repos/octocat/Hello-World",
        json=mock_github_response,
        status=200,
    )

    runner = CliRunner()
    result = runner.invoke(main, ["octocat/Hello-World", "--verbose"])

    assert result.exit_code == 0
    assert "Fetching statistics" in result.output
