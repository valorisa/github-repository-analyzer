# Usage Guide

Comprehensive guide for using GitHub Repository Analyzer in various scenarios.

## Table of Contents

- [Basic Usage](#basic-usage)
- [Authentication](#authentication)
- [Output Formats](#output-formats)
- [Activity Trends](#activity-trends)
- [Batch Processing](#batch-processing)
- [Configuration File](#configuration-file)
- [Advanced Usage](#advanced-usage)
- [Common Workflows](#common-workflows)

---

## Basic Usage

### Analyze a Single Repository

```bash
# Simplest form - output to stdout as JSON
gh-stats octocat/Hello-World

# Save to file
gh-stats octocat/Hello-World --output hello-world-stats.json

# Use CSV format
gh-stats octocat/Hello-World --format csv --output stats.csv
```

### Verbose Mode

```bash
# Enable verbose logging to see API requests and responses
gh-stats octocat/Hello-World --verbose

# Output includes:
# - API endpoints called
# - Rate limit headers
# - Response times
# - Error details
```

### Dry Run Mode

```bash
# Preview API requests without actually making them
gh-stats octocat/Hello-World --dry-run

# Useful for:
# - Checking rate limit impact before batch operations
# - Validating repository names
# - Testing configuration
```

---

## Authentication

### Using Environment Variables

```bash
# Set token in current shell session
export GITHUB_TOKEN="ghp_your_token_here"
gh-stats octocat/Hello-World

# Set token inline for single command
GITHUB_TOKEN="ghp_your_token_here" gh-stats octocat/Hello-World
```

### Using .env Files

```bash
# Create .env file in project directory
echo "GITHUB_TOKEN=ghp_your_token_here" > .env

# Tool automatically loads .env if present
gh-stats octocat/Hello-World
```

### Token via Command-Line

```bash
# Pass token directly (not recommended for security)
gh-stats octocat/Hello-World --token ghp_your_token_here
```

### Token Scopes

**For public repositories:**

- No scopes required
- Can use token without any permissions
- Still benefits from higher rate limit (5000/hour vs 60/hour)

**For private repositories:**

- Classic token: `repo` scope
- Fine-grained token: `Contents` read permission

**Recommended setup (fine-grained token):**

1. Go to GitHub Settings → Developer settings → Personal access tokens → Fine-grained tokens
2. Generate new token with:
   - **Repository access**: Only select repositories (choose specific repos)
   - **Permissions**: `Metadata` (read) and `Contents` (read)
   - **Expiration**: 90 days (rotate regularly)

---

## Output Formats

### JSON Format

**Advantages:**

- Full type preservation
- Nested data structures
- Easy programmatic parsing
- Human-readable with pretty-printing

**Example:**

```bash
gh-stats octocat/Hello-World --format json --output stats.json
```

**Output structure:**

```json
{
  "repository": {
    "owner": "octocat",
    "name": "Hello-World",
    "full_name": "octocat/Hello-World",
    "stars": 12345,
    "forks": 6789,
    "watchers": 2345,
    "open_issues": 42,
    "closed_issues": 1234,
    "contributors": 56,
    "created_at": "2011-01-26T19:01:12Z",
    "updated_at": "2026-05-29T10:30:00Z",
    "language": "Python",
    "license": "MIT",
    "size_kb": 2048,
    "default_branch": "main"
  },
  "metadata": {
    "fetched_at": "2026-05-29T17:00:00Z",
    "tool_version": "0.1.0",
    "api_rate_limit_remaining": 4876,
    "api_rate_limit_reset": "2026-05-29T18:00:00Z"
  }
}
```

### CSV Format

**Advantages:**

- Import into Excel/Google Sheets
- Flat data structure
- Smaller file size
- Easy filtering and sorting

**Example:**

```bash
gh-stats octocat/Hello-World --format csv --output stats.csv
```

**Output structure:**

```csv
owner,name,stars,forks,watchers,open_issues,closed_issues,contributors,language,license,created_at,updated_at
octocat,Hello-World,12345,6789,2345,42,1234,56,Python,MIT,2011-01-26T19:01:12Z,2026-05-29T10:30:00Z
```

---

## Activity Trends

Analyze repository activity over time periods.

### Available Periods

- `7d` - Last 7 days
- `30d` - Last 30 days
- `90d` - Last 90 days
- `1y` - Last year

### Examples

```bash
# Last 30 days of activity
gh-stats torvalds/linux --trends 30d

# Last week of activity, save to JSON
gh-stats microsoft/vscode --trends 7d --output vscode-trends.json
```

### Trends Data Structure

```json
{
  "repository": { /* ... */ },
  "trends": {
    "period": "30d",
    "commit_count": 145,
    "avg_commits_per_day": 4.83,
    "active_contributors": 12,
    "new_issues": 23,
    "closed_issues": 18,
    "merged_pull_requests": 34,
    "avg_issue_resolution_time_hours": 48.5
  }
}
```

### Trend Analysis Use Cases

**Monthly project reports:**

```bash
# Analyze activity for monthly standup
gh-stats myorg/myrepo --trends 30d --output monthly-report.json
```

**Contributor activity tracking:**

```bash
# Check active contributors in last quarter
gh-stats myorg/myrepo --trends 90d | jq '.trends.active_contributors'
```

**Issue velocity monitoring:**

```bash
# Track issue resolution time
gh-stats myorg/myrepo --trends 30d | jq '.trends.avg_issue_resolution_time_hours'
```

---

## Batch Processing

Analyze multiple repositories in a single run.

### Creating Input File

```bash
# Create repos.txt with one repository per line
cat > repos.txt <<EOF
octocat/Hello-World
torvalds/linux
microsoft/vscode
python/cpython
golang/go
EOF
```

### Batch Commands

```bash
# Process all repositories, save to CSV
gh-stats --repos repos.txt --format csv --output batch-stats.csv

# With activity trends
gh-stats --repos repos.txt --trends 30d --format json --output batch-trends.json

# Verbose mode for debugging
gh-stats --repos repos.txt --verbose --output batch.json
```

### Batch Processing Best Practices

**Split large files:**

```bash
# Process 50 repos at a time to avoid rate limit issues
split -l 50 repos.txt batch_
for file in batch_*; do
  gh-stats --repos $file --output "stats_${file}.csv"
done
```

**Progress tracking:**

```bash
# Use verbose mode to see progress
gh-stats --repos repos.txt --verbose 2>&1 | tee batch.log
```

**Parallel processing (advanced):**

```bash
# Process multiple files in parallel with different tokens
export GITHUB_TOKEN_1="ghp_token_1"
export GITHUB_TOKEN_2="ghp_token_2"

GITHUB_TOKEN=$GITHUB_TOKEN_1 gh-stats --repos batch_1.txt --output stats_1.csv &
GITHUB_TOKEN=$GITHUB_TOKEN_2 gh-stats --repos batch_2.txt --output stats_2.csv &
wait
```

---

## Configuration File

Create `~/.github-stats.yaml` for persistent settings.

### Example Configuration

```yaml
# GitHub API settings
github:
  token: ghp_your_token_here  # Can also use GITHUB_TOKEN env var
  api_url: https://api.github.com  # Override for GitHub Enterprise

# Default output settings
defaults:
  format: json
  output_dir: ~/github-stats-reports
  trend_period: 30d
  verbose: false

# Rate limit behavior
rate_limit:
  respect_limits: true
  retry_on_exceed: true
  max_retries: 3
  backoff_factor: 2

# Batch processing
batch:
  max_concurrent: 5
  delay_between_requests_ms: 100
```

### Configuration Precedence

Settings are loaded in this order (later overrides earlier):

1. Configuration file (`~/.github-stats.yaml`)
2. Environment variables (`GITHUB_TOKEN`, `GITHUB_API_URL`)
3. Command-line arguments (`--token`, `--format`, etc.)

### Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `GITHUB_TOKEN` | Personal access token | `ghp_abc123...` |
| `GITHUB_API_URL` | API endpoint URL | `https://api.github.com` |
| `GH_STATS_CONFIG` | Config file path | `~/.config/github-stats.yaml` |

---

## Advanced Usage

### GitHub Enterprise Server

```bash
# Set API URL for GitHub Enterprise
export GITHUB_API_URL="https://github.company.com/api/v3"
gh-stats companyorg/repo
```

### Custom Output Directory

```bash
# Save all outputs to specific directory
mkdir -p ~/reports/github-stats
gh-stats octocat/Hello-World --output ~/reports/github-stats/hello-world.json
```

### Filtering Output with jq

```bash
# Extract only star count
gh-stats octocat/Hello-World | jq '.repository.stars'

# Get top 5 repositories by stars (batch mode)
gh-stats --repos repos.txt | jq -r '.repository | "\(.stars)\t\(.full_name)"' | sort -rn | head -5

# Check rate limit remaining
gh-stats octocat/Hello-World | jq '.metadata.api_rate_limit_remaining'
```

### Combining with Other Tools

**Export to SQLite:**

```bash
# Install sqlite-utils: pip install sqlite-utils
gh-stats --repos repos.txt --format json | \
  sqlite-utils insert stats.db repositories - --pk full_name
```

**Generate Markdown Report:**

```bash
# Create simple markdown table
echo "| Repository | Stars | Forks |" > report.md
echo "|------------|-------|-------|" >> report.md
gh-stats --repos repos.txt | jq -r '.repository | "| \(.full_name) | \(.stars) | \(.forks) |"' >> report.md
```

---

## Common Workflows

### Workflow 1: Monthly Open Source Project Report

```bash
#!/bin/bash
# monthly-report.sh

DATE=$(date +%Y-%m)
OUTPUT_DIR="reports/$DATE"
mkdir -p $OUTPUT_DIR

# Analyze main repositories
gh-stats myorg/backend --trends 30d --output $OUTPUT_DIR/backend.json
gh-stats myorg/frontend --trends 30d --output $OUTPUT_DIR/frontend.json
gh-stats myorg/mobile --trends 30d --output $OUTPUT_DIR/mobile.json

# Generate summary
echo "# Monthly Report - $DATE" > $OUTPUT_DIR/summary.md
echo "" >> $OUTPUT_DIR/summary.md
jq -r '"## Backend\n- Stars: \(.repository.stars)\n- New commits: \(.trends.commit_count)"' $OUTPUT_DIR/backend.json >> $OUTPUT_DIR/summary.md
jq -r '"## Frontend\n- Stars: \(.repository.stars)\n- New commits: \(.trends.commit_count)"' $OUTPUT_DIR/frontend.json >> $OUTPUT_DIR/summary.md
```

### Workflow 2: Competitor Analysis

```bash
#!/bin/bash
# competitor-analysis.sh

# Create list of competitor repos
cat > competitors.txt <<EOF
competitor1/product
competitor2/product
competitor3/product
EOF

# Fetch stats
gh-stats --repos competitors.txt --format csv --output competitors.csv

# Compare with our product
gh-stats myorg/product --format csv --output our-product.csv

# Merge and sort by stars
cat competitors.csv our-product.csv | sort -t, -k3 -rn
```

### Workflow 3: CI/CD Integration

```bash
#!/bin/bash
# .github/workflows/weekly-stats.yml equivalent

# Fetch stats for monitored repositories
gh-stats myorg/repo --trends 7d --output weekly-stats.json

# Check if stars decreased (alert condition)
STARS=$(jq '.repository.stars' weekly-stats.json)
PREV_STARS=$(cat last-week-stats.json | jq '.repository.stars')

if [ "$STARS" -lt "$PREV_STARS" ]; then
  echo "⚠️ Stars decreased from $PREV_STARS to $STARS"
  # Send alert (Slack, email, etc.)
fi

# Save for next week
cp weekly-stats.json last-week-stats.json
```

---

## Troubleshooting

See [README.md Troubleshooting section](../README.md#troubleshooting) for common errors and solutions.

---

**Last Updated**: 2026-05-29  
**Version**: 0.1.0
