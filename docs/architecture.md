# Architecture Documentation

## System Overview

GitHub Repository Analyzer is a command-line tool built with Python 3.10+ that interfaces with GitHub's REST API v3 to extract repository metrics and export them in multiple formats.

## Architecture Diagram

```mermaid
graph TB
    subgraph "CLI Layer"
        A[gh-stats Command] --> B[Argument Parser]
        B --> C[Config Loader]
    end
    
    subgraph "Core Logic"
        C --> D[GitHub API Client]
        D --> E{Token Valid?}
        E -->|Yes| F[Rate Limit Manager]
        E -->|No| G[Auth Error]
        F --> H{Within Limits?}
        H -->|Yes| I[Repository Fetcher]
        H -->|No| J[Wait/Retry Logic]
        J --> F
        I --> K[Metrics Parser]
    end
    
    subgraph "Data Processing"
        K --> L[Statistics Calculator]
        L --> M[Trends Analyzer]
        M --> N{Output Format}
    end
    
    subgraph "Export Layer"
        N -->|JSON| O[JSON Serializer]
        N -->|CSV| P[CSV Writer]
        O --> Q[File Writer / Stdout]
        P --> Q
    end
    
    subgraph "External Services"
        I -.->|HTTPS| R[GitHub API v3]
        R -.->|Response| I
    end
    
    style E fill:#fff3cd
    style F fill:#d1ecf1
    style L fill:#d4edda
    style Q fill:#f8d7da
    style R fill:#e2e3e5
```

## Component Breakdown

### 1. CLI Layer

**Purpose**: User interface and command-line argument handling

**Files**:

- `src/github_stats/cli.py` - Main entry point, argument parsing with `argparse`
- `src/github_stats/config.py` - Configuration file loading (`~/.github-stats.yaml`)

**Responsibilities**:

- Parse command-line arguments (`--format`, `--output`, `--trends`, etc.)
- Load configuration from environment variables and config files
- Validate user inputs (repository format, file paths, time periods)
- Display help messages and usage examples

### 2. GitHub API Client

**Purpose**: Interface with GitHub REST API v3

**Files**:

- `src/github_stats/api.py` - API client with authentication
- `src/github_stats/auth.py` - Token management and validation
- `src/github_stats/rate_limit.py` - Rate limit detection and handling

**Responsibilities**:

- Authenticate using personal access tokens
- Make HTTP requests to GitHub API endpoints
- Handle API errors (401, 403, 404, 422, 5xx)
- Respect rate limits (5000 req/hour authenticated, 60/hour unauthenticated)
- Implement retry logic with exponential backoff

**API Endpoints Used**:

| Endpoint | Purpose | Rate Cost |
|----------|---------|-----------|
| `GET /repos/{owner}/{repo}` | Basic repository metadata | 1 |
| `GET /repos/{owner}/{repo}/contributors` | Contributor list | 1 |
| `GET /repos/{owner}/{repo}/commits` | Recent commits for trends | 1 per page |
| `GET /repos/{owner}/{repo}/issues` | Open/closed issues count | 1 |
| `GET /rate_limit` | Check remaining quota | 0 |

### 3. Metrics Parser

**Purpose**: Extract and transform raw API data into structured metrics

**Files**:

- `src/github_stats/metrics.py` - Metric extraction logic
- `src/github_stats/models.py` - Data models (dataclasses)

**Data Models**:

```python
@dataclass
class RepositoryStats:
    owner: str
    name: str
    stars: int
    forks: int
    watchers: int
    open_issues: int
    closed_issues: int
    contributors: int
    created_at: datetime
    updated_at: datetime
    language: str | None
    license: str | None

@dataclass
class ActivityTrends:
    period: str  # "7d", "30d", "90d", "1y"
    commit_count: int
    avg_commits_per_day: float
    active_contributors: int
    issue_resolution_time_avg: timedelta | None
```

### 4. Trends Analyzer

**Purpose**: Calculate activity trends over time periods

**Files**:

- `src/github_stats/trends.py` - Trend calculation algorithms

**Calculations**:

- **Commit frequency**: Count commits in period, calculate daily average
- **Contributor activity**: Unique contributors in period
- **Issue resolution time**: Average time between issue open and close
- **Pull request velocity**: Average time to merge PRs

### 5. Export Layer

**Purpose**: Serialize data to output formats

**Files**:

- `src/github_stats/export/json.py` - JSON serialization
- `src/github_stats/export/csv.py` - CSV writer with proper escaping

**Output Formats**:

**JSON**:

```json
{
  "repository": {
    "owner": "octocat",
    "name": "Hello-World",
    "stars": 12345,
    "forks": 6789,
    "watchers": 2345,
    "open_issues": 42,
    "closed_issues": 1234,
    "contributors": 56,
    "language": "Python",
    "license": "MIT"
  },
  "trends": {
    "period": "30d",
    "commit_count": 145,
    "avg_commits_per_day": 4.8,
    "active_contributors": 12
  },
  "metadata": {
    "fetched_at": "2026-05-29T17:00:00Z",
    "api_rate_limit_remaining": 4876
  }
}
```

**CSV**:

```csv
owner,name,stars,forks,watchers,open_issues,closed_issues,contributors,language,license
octocat,Hello-World,12345,6789,2345,42,1234,56,Python,MIT
```

## Data Flow

### Single Repository Analysis

1. **User invokes**: `gh-stats octocat/Hello-World --format json`
2. **CLI parses** arguments and loads config
3. **Auth manager** retrieves token from `GITHUB_TOKEN` environment variable
4. **API client** makes request to `GET /repos/octocat/Hello-World`
5. **Rate limit manager** checks remaining quota (pre-flight check)
6. **Metrics parser** extracts stats from API response
7. **JSON serializer** formats data
8. **Output** to stdout or file

### Batch Processing

1. **User invokes**: `gh-stats --repos repos.txt --format csv --output batch.csv`
2. **CLI reads** `repos.txt` (one repository per line)
3. **For each repository**:
   - API client fetches data
   - Rate limit manager enforces delays if needed
   - Metrics parser extracts stats
4. **CSV writer** aggregates all results into single file
5. **Output** to `batch.csv`

## Error Handling

### Error Types

| Error | HTTP Code | Handling Strategy |
|-------|-----------|-------------------|
| Authentication Failed | 401 | Immediate exit with error message |
| Rate Limit Exceeded | 403 | Wait for reset time, then retry |
| Repository Not Found | 404 | Skip repository, log warning |
| Validation Error | 422 | Log error details, skip repository |
| Server Error | 5xx | Retry with exponential backoff (3 attempts) |

### Retry Logic

```python
def fetch_with_retry(url: str, max_retries: int = 3) -> Response:
    for attempt in range(max_retries):
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            return response
        except requests.HTTPError as e:
            if e.response.status_code >= 500 and attempt < max_retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff
                time.sleep(wait_time)
            else:
                raise
```

## Security Architecture

### Token Storage

- Tokens are **never** logged or printed
- Stored in environment variables or secure config files
- Config files must have `600` permissions (owner read/write only)
- No tokens in version control (enforced by `.gitignore`)

### API Communication

- All API calls use HTTPS (enforced by `requests` library)
- TLS 1.2+ required
- Certificate validation enabled (default)
- No custom certificate authorities

### Input Validation

- Repository names validated against regex: `^[a-zA-Z0-9_-]+/[a-zA-Z0-9_.-]+$`
- File paths validated before writing (no directory traversal)
- Output formats validated against allowlist: `["json", "csv"]`

## Performance Characteristics

### API Rate Limits

- **Authenticated**: 5000 requests/hour
- **Unauthenticated**: 60 requests/hour
- **GraphQL** (future): 5000 points/hour (not yet implemented)

### Memory Usage

- **Single repository**: ~100 KB memory footprint
- **Batch (100 repos)**: ~10 MB memory footprint
- Streaming CSV writer for large batches (constant memory)

### Execution Time

- **Single repository**: 1-2 seconds (network latency dependent)
- **Batch (50 repos)**: 1-2 minutes (sequential processing)
- **Batch (500 repos)**: 10-20 minutes (rate limit dependent)

## Extensibility Points

### Adding New Metrics

1. Add field to `RepositoryStats` dataclass in `models.py`
2. Extract metric in `metrics.py` from API response
3. Update JSON/CSV serializers to include new field
4. Add tests in `tests/test_metrics.py`

### Adding New Export Formats

1. Create `src/github_stats/export/{format}.py`
2. Implement `export_stats(stats: RepositoryStats, output: Path) -> None`
3. Register format in `cli.py` argument parser
4. Add tests in `tests/test_export.py`

### Adding New API Endpoints

1. Add method to `GitHubClient` in `api.py`
2. Define response model in `models.py`
3. Update rate limit calculations in `rate_limit.py`
4. Add integration tests in `tests/test_integration.py`

## Testing Strategy

### Test Pyramid

- **Unit tests** (70%): Fast, isolated component tests
- **Integration tests** (20%): API client with mock responses
- **End-to-end tests** (10%): Full CLI workflow with real API (CI only)

### Mock Strategy

- GitHub API responses mocked using `responses` library
- Fixture data in `tests/fixtures/github_responses.json`
- Rate limit headers injected in mock responses
- Real API calls only in integration tests (using `GITHUB_TOKEN` secret)

## Deployment Architecture

### PyPI Package

- Package name: `github-repository-analyzer`
- Entry point: `gh-stats` command installed in `bin/`
- Dependencies pinned with `~=` constraints for security
- Wheels built for Python 3.10, 3.11, 3.12

### Docker Container (Future)

- Base image: `python:3.12-slim`
- Multi-stage build for minimal size
- Token passed via environment variable
- Volume mount for output directory

## Future Enhancements

### GraphQL API Migration

- Batch queries to reduce API calls (50 repos in 1 request)
- Custom field selection to minimize data transfer
- Pagination with cursors instead of page numbers

### Caching Layer

- Cache repository metadata for configurable TTL (default: 1 hour)
- Cache key: `{owner}/{repo}:{sha}` for immutable data
- Backend: SQLite database in `~/.cache/github-stats/`

### Interactive Mode

- Rich CLI with progress bars and live stats
- Real-time rate limit display
- Interactive repository selection with fuzzy search

---

**Last Updated**: 2026-05-29  
**Version**: 0.1.0  
**Author**: valorisa
