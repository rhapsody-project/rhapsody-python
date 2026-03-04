# Rhapsody Project

A collection of independent, reusable Python libraries for building web applications. Each package is self-contained and can be installed individually.

## Packages

| Package | Description |
|---|---|
| [`rhapsody-core`](packages/rhapsody-core) | Core utilities: UUIDv7 generation and Base57 shortcode generation |
| [`rhapsody-audit`](packages/rhapsody-audit) | Abstract audit logging with FastAPI and SQLAlchemy integration |
| [`rhapsody-datatools`](packages/rhapsody-datatools) | Data parsing and population utilities for XML, JSON, and YAML |
| [`rhapsody-forum`](packages/rhapsody-forum) | Base forum models and interfaces (categories, topics, posts, polls) |
| [`rhapsody-performance`](packages/rhapsody-performance) | Profiling and performance diagnostics for Python web applications |
| [`rhapsody-security`](packages/rhapsody-security) | Core security interfaces and utilities for Python web applications |
| [`rhapsody-signal`](packages/rhapsody-signal) | Event dispatcher framework inspired by Symfony EventDispatcher |
| [`rhapsody-social`](packages/rhapsody-social) | Social networking primitives: activities, profiles, comments, endorsements |

## Requirements

- Python 3.13+
- [uv](https://docs.astral.sh/uv/)
- [Task](https://taskfile.dev/) (optional, for development commands)

## Quick Start

### Install a package

```bash
# Install a single package into your project
uv add rhapsody-signal
uv add rhapsody-social
```

### Development setup

Clone the repo and sync all workspace dependencies:

```bash
git clone <repo-url>
cd rhapsody-project
uv sync --all-packages --all-groups
```

### Run tests

```bash
# All packages
task test

# With coverage
task test:cov

# Single package
task test:pkg PKG=rhapsody-signal
```

### Lint and format

```bash
# Check formatting
task format:check

# Apply formatting
task format

# Run flake8
task lint:flake8
```

### Full CI pipeline

```bash
task ci
```
