"""Command-line interface for GitHub Repository Analyzer."""

import sys
from pathlib import Path
from typing import Optional

import click
import requests

__version__ = "0.1.0"


class GitHubAPIError(Exception):
    """Base exception for GitHub API errors."""

    pass


class AuthenticationError(GitHubAPIError):
    """Raised when authentication fails."""

    pass


class RateLimitError(GitHubAPIError):
    """Raised when API rate limit is exceeded."""

    pass


class RepositoryNotFoundError(GitHubAPIError):
    """Raised when repository is not found."""

    pass


def fetch_repository_stats(
    owner: str, repo: str, token: Optional[str] = None
) -> dict[str, str | int]:
    """Fetch basic repository statistics from GitHub API.

    Args:
        owner: Repository owner username or organization
        repo: Repository name
        token: Optional GitHub personal access token

    Returns:
        Dictionary containing repository statistics

    Raises:
        AuthenticationError: If token is invalid
        RateLimitError: If API rate limit is exceeded
        RepositoryNotFoundError: If repository doesn't exist
    """
    url = f"https://api.github.com/repos/{owner}/{repo}"
    headers = {"Accept": "application/vnd.github.v3+json"}

    if token:
        headers["Authorization"] = f"token {token}"

    try:
        response = requests.get(url, headers=headers, timeout=30)

        if response.status_code == 401:
            raise AuthenticationError("Invalid GitHub token")
        elif response.status_code == 403:
            if "rate limit" in response.text.lower():
                raise RateLimitError("API rate limit exceeded")
            raise GitHubAPIError(f"Access forbidden: {response.text}")
        elif response.status_code == 404:
            raise RepositoryNotFoundError(f"Repository {owner}/{repo} not found")

        response.raise_for_status()
        data = response.json()

        return {
            "owner": data["owner"]["login"],
            "name": data["name"],
            "stars": data["stargazers_count"],
            "forks": data["forks_count"],
            "watchers": data["watchers_count"],
            "open_issues": data["open_issues_count"],
            "language": data.get("language"),
            "license": data.get("license", {}).get("spdx_id") if data.get("license") else None,
        }

    except requests.RequestException as e:
        raise GitHubAPIError(f"API request failed: {e}") from e


@click.command()
@click.argument("repository", required=False)
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["json", "csv"]),
    default="json",
    help="Output format (default: json)",
)
@click.option("--output", "output_file", type=click.Path(), help="Output file path")
@click.option("--token", "token", envvar="GITHUB_TOKEN", help="GitHub personal access token")
@click.option("--verbose", "-v", is_flag=True, help="Enable verbose logging")
@click.option("--version", is_flag=True, help="Show version and exit")
def main(
    repository: Optional[str],
    output_format: str,
    output_file: Optional[str],
    token: Optional[str],
    verbose: bool,
    version: bool,
) -> None:
    """GitHub Repository Analyzer - Extract repository statistics.

    REPOSITORY: Repository in format 'owner/repo' (e.g., 'octocat/Hello-World')

    Examples:
        gh-stats octocat/Hello-World
        gh-stats octocat/Hello-World --format csv --output stats.csv
        gh-stats octocat/Hello-World --token ghp_your_token
    """
    if version:
        click.echo(f"gh-stats version {__version__}")
        sys.exit(0)

    if not repository:
        click.echo("Error: Missing repository argument", err=True)
        click.echo("Usage: gh-stats REPOSITORY [OPTIONS]", err=True)
        click.echo("Try 'gh-stats --help' for more information.", err=True)
        sys.exit(1)

    # Validate repository format
    if "/" not in repository or repository.count("/") != 1:
        click.echo(f"Error: Invalid repository format '{repository}'", err=True)
        click.echo("Expected format: owner/repo (e.g., 'octocat/Hello-World')", err=True)
        sys.exit(1)

    owner, repo = repository.split("/")

    if verbose:
        click.echo(f"Fetching statistics for {owner}/{repo}...")
        if token:
            click.echo("Using authenticated API requests")

    try:
        stats = fetch_repository_stats(owner, repo, token)

        if output_format == "json":
            import json

            output = json.dumps({"repository": stats}, indent=2)
        else:  # csv
            import csv
            import io

            buffer = io.StringIO()
            writer = csv.DictWriter(buffer, fieldnames=stats.keys())
            writer.writeheader()
            writer.writerow(stats)
            output = buffer.getvalue()

        if output_file:
            Path(output_file).write_text(output)
            if verbose:
                click.echo(f"Statistics saved to {output_file}")
        else:
            click.echo(output)

    except AuthenticationError as e:
        click.echo(f"Authentication Error: {e}", err=True)
        click.echo("Generate a token at: https://github.com/settings/tokens", err=True)
        sys.exit(1)
    except RateLimitError as e:
        click.echo(f"Rate Limit Error: {e}", err=True)
        click.echo("Wait for rate limit reset or use authenticated requests", err=True)
        sys.exit(1)
    except RepositoryNotFoundError as e:
        click.echo(f"Not Found: {e}", err=True)
        sys.exit(1)
    except GitHubAPIError as e:
        click.echo(f"API Error: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
