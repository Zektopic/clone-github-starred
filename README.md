# GitHub Repository Cloner

[![Python CI](https://github.com/Zektopic/clone-github-starred/actions/workflows/ci.yml/badge.svg)](https://github.com/Zektopic/clone-github-starred/actions/workflows/ci.yml)
![Python 3.x](https://img.shields.io/badge/python-3.x-blue.svg)
![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)

`clone-github-starred` is a Python CLI tool (`github_clone.py`) that automates cloning and updating GitHub repositories—either all repositories starred by a user or all repositories belonging to an organization.

## Table of Contents

- [Features](#features)
- [Repository Structure](#repository-structure)
- [Requirements](#requirements)
- [Installation & Quick Start](#installation--quick-start)
- [Configuration & CLI Options](#configuration--cli-options)
- [JSON Summary Output](#json-summary-output)
- [Security & Hardening](#security--hardening)
- [Zektopic SaaS Product Plan & Architecture](#zektopic-saas-product-plan--architecture)
- [Troubleshooting](#troubleshooting)
- [Contributing & Testing](#contributing--testing)
- [License](#license)

## Features

- Clone all starred repositories for a user (`--starred`).
- Clone all repositories from a GitHub organization (`--org`).
- Read authentication token from the `GITHUB_TOKEN` environment variable (recommended) or `--token`.
- Handles GitHub API pagination and rate-limit resets automatically (`X-RateLimit-Remaining` / `X-RateLimit-Reset`).
- Skips already cloned repositories by default, or fast-forward updates them (`git pull --ff-only`) with `--update`.
- Preview planned actions safely without modifying local files via `--dry-run`.
- Export machine-readable execution telemetry via `--json-summary`.
- Configurable HTTP request timeout via `--timeout` (default: `30` seconds).
- Hardened input validation against path traversal, cross-origin pagination token leakage, git option injection, and unsafe clone URL schemes.

## Repository Structure

```text
clone-github-starred/
├── .github/
│   ├── dependabot.yml          # Automated pip & GitHub Actions dependency updates
│   └── workflows/ci.yml        # Python CI workflow (py_compile + unittest)
├── docs/
│   └── ZEKTOPIC_SAAS_PLAN.md   # ZekMirror / Zektopic SaaS product & architecture plan
├── tests/
│   ├── __init__.py
│   ├── README.md               # Unit test suite documentation
│   └── test_github_clone.py    # Unit tests (mocked GitHub API, GitPython, CLI)
├── .env.example                # Example environment variable template
├── .gitignore
├── github_clone.py             # Main CLI implementation
├── README.md
├── requirements.txt            # Pinned Python dependencies (requests, GitPython)
└── SECURITY.md                 # Vulnerability disclosure policy & token guidance
```

## Requirements

- Python 3.x
- `requests` (`2.34.2` in `requirements.txt`)
- `GitPython` (`3.2.1` in `requirements.txt`)
- `git` CLI available on `PATH` (required by `GitPython`)
- A GitHub Personal Access Token (PAT) via `GITHUB_TOKEN` or `--token`

## Installation & Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/Zektopic/clone-github-starred.git
cd clone-github-starred
```

### 2. Install Dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure Your Token & Run

Set `GITHUB_TOKEN` in your environment (see `.env.example`):

```bash
export GITHUB_TOKEN=your_github_pat_here
```

#### Clone starred repositories for a user

```bash
python3 github_clone.py --starred YOUR_USERNAME
```

#### Clone repositories from an organization

```bash
python3 github_clone.py --org ORGANIZATION_NAME
```

#### Preview and fast-forward update existing clones with a JSON summary

```bash
python3 github_clone.py --starred YOUR_USERNAME --clone-dir my_starred_repos --update --dry-run
python3 github_clone.py --starred YOUR_USERNAME --clone-dir my_starred_repos --update --json-summary summary.json
```

## Configuration & CLI Options

| Option | Default | Description |
| --- | --- | --- |
| `--token TOKEN` | `$GITHUB_TOKEN` | GitHub Personal Access Token. Prefer `GITHUB_TOKEN` env var to avoid exposing tokens in shell history or process lists. |
| `--starred USERNAME` | *(mutually exclusive with `--org`)* | Clone starred repositories for the specified GitHub user. |
| `--org ORG_NAME` | *(mutually exclusive with `--starred`)* | Clone repositories from the specified GitHub organization. |
| `--clone-dir DIR` | `repos` | Directory to clone repositories into. |
| `--update` | `False` | Run fast-forward `git pull --ff-only` on repositories that already exist in `--clone-dir`. |
| `--dry-run` | `False` | Print planned clone/update actions without creating directories or modifying local repositories. |
| `--json-summary PATH` | `None` | Write a JSON summary of processed repositories to `PATH`. |
| `--timeout SECONDS` | `30` | Positive HTTP request timeout in seconds for GitHub API calls. |

**Exit codes:**
- `0`: All repositories processed without errors.
- `1`: API fetch error, invalid input/URL, or one or more repository clone/update failures.
- `2`: Invalid CLI arguments or missing token.
- `130`: Interrupted by user (`Ctrl+C`).

## JSON Summary Output

When `--json-summary PATH` is provided, the CLI writes a JSON document with the following schema:

```json
{
  "mode": "starred",
  "target": "YOUR_USERNAME",
  "total_found": 3,
  "cloned": 1,
  "updated": 1,
  "skipped": 1,
  "failed": 0,
  "dry_run": false
}
```

## Security & Hardening

- **Token safety:** Prefer `GITHUB_TOKEN` over `--token` CLI arguments. Secret tokens are also redacted (`***`) from printed fetch error messages.
- **Pagination safety:** Pagination `Link` headers (`next`) are validated to match the original API scheme and host (`https://api.github.com`) before sending `Authorization` headers.
- **Path traversal & Git injection protection:** Repository names containing `/`, `\`, null bytes, `.` / `..`, or leading `-` are rejected, target paths are verified to stay within `--clone-dir`, and clone URLs are restricted to `http`/`https` schemes without leading `-` flags.
- **Timeouts:** All GitHub API requests enforce a timeout (`--timeout`, default `30s`) to prevent indefinite hangs.
- See [SECURITY.md](SECURITY.md) for responsible disclosure instructions.

## Zektopic SaaS Product Plan & Architecture

Looking at how this CLI scales into **ZekMirror** and the broader **Zektopic** SaaS suite? See [docs/ZEKTOPIC_SAAS_PLAN.md](docs/ZEKTOPIC_SAAS_PLAN.md) for the complete roadmap covering Market Analysis, Product tiers, Website IA, Marketing funnel, WorkFlows, Support SLAs, and multi-tenant cloud Architecture.

## Troubleshooting

- Ensure your PAT has the necessary permissions to read repository data (`GITHUB_TOKEN` or `--token`).
- Verify your network connection or increase `--timeout` if GitHub API requests time out.
- Existing repositories are skipped unless `--update` is passed; `--update` uses fast-forward-only pulls (`ff_only=True`) to avoid overwriting local changes. If an existing directory in `--clone-dir` is not a valid Git repository, `--update` logs an error and increments `failed` rather than crashing.

## Contributing & Testing

Contributions via issues and pull requests are welcome. Before opening a PR, run the syntax check and unit test suite locally:

```bash
python3 -m py_compile github_clone.py
python3 -m unittest discover -s tests -v
```

## License

This project is licensed under the MIT License.
