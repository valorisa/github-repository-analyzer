# Pull Request

## Description

<!-- Provide a clear and concise description of what this PR does -->

## Type of Change

<!-- Mark the appropriate option with an 'x' -->

- [ ] 🐛 Bug fix (non-breaking change which fixes an issue)
- [ ] ✨ New feature (non-breaking change which adds functionality)
- [ ] 💥 Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] 📝 Documentation update
- [ ] 🎨 Style/formatting changes
- [ ] ♻️ Code refactoring (no functional changes)
- [ ] 🧪 Test updates
- [ ] 🔧 Configuration changes

## Related Issues

<!-- Link related issues using keywords: Closes #123, Fixes #456, Relates to #789 -->

Closes #

## Changes Made

<!-- List the specific changes made in this PR -->

-
-
-

## Testing Performed

<!-- Describe the testing you've done -->

- [ ] Unit tests pass (`make test`)
- [ ] Type checking passes (`make typecheck`)
- [ ] Linting passes (`make lint`)
- [ ] Security checks pass (`make security`)
- [ ] Manual testing performed
- [ ] Tested with Python 3.10, 3.11, and 3.12
- [ ] Tested with both public and private repositories
- [ ] Tested rate limit handling

### Test Results

<!-- Include relevant test output or examples -->

```text
[Paste test output here]
```

## API Changes

<!-- If this PR changes the CLI interface or adds new options -->

**Before:**

```bash
# Old command syntax
```

**After:**

```bash
# New command syntax
```

## Screenshots (if applicable)

<!-- Add screenshots for CLI output changes -->

## Checklist

<!-- Mark completed items with an 'x' -->

### General

- [ ] My code follows the style guidelines of this project
- [ ] I have performed a self-review of my own code
- [ ] I have commented my code where necessary
- [ ] My changes generate no new warnings or errors
- [ ] I have checked for typos and grammar issues

### Documentation

- [ ] I have updated relevant documentation
- [ ] I have updated usage examples if needed
- [ ] I have updated CHANGELOG.md under `[Unreleased]`
- [ ] API changes are documented in README.md

### Testing

- [ ] I have added tests for new functionality
- [ ] All existing tests pass
- [ ] Test coverage has not decreased (minimum 90%)
- [ ] I have tested error handling and edge cases

### Security

- [ ] No secrets or tokens are committed
- [ ] Input validation is in place for new features
- [ ] Security audit passes (`make security`)

### Commits

- [ ] My commits follow the Conventional Commits specification
- [ ] Commit messages are clear and descriptive
- [ ] I have squashed unnecessary commits

## Breaking Changes

<!-- If this is a breaking change, describe what breaks and the migration path -->

None / [Describe breaking changes and migration steps]

## Performance Impact

<!-- Describe any performance implications -->

## Additional Context

<!-- Add any other context about the PR here -->

## Reviewer Notes

<!-- Any specific areas you'd like reviewers to focus on? -->

---

## Post-Merge Checklist

<!-- To be completed by maintainers after merge -->

- [ ] Version bumped in `pyproject.toml`
- [ ] CHANGELOG.md updated
- [ ] Release notes prepared (if applicable)
- [ ] PyPI package published (if version bump)
