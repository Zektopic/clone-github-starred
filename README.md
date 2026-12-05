# GitHub Repository Cloner

![Python CI](.github/workflows/ci.yml/badge.svg)

This Python script automates the process of cloning and refreshing repositories from GitHub. It can clone all repositories starred by a user or all repositories from a specific organization.

## Features
- Clone all starred repositories for a user (`--starred`).
- Clone all repositories from a GitHub organization (`--org`).
- Read authentication token from `--token` or the `GITHUB_TOKEN` environment variable.
- Handles GitHub API pagination and rate-limit resets automatically.
- Skips already cloned repositories by default, or fast-forward updates them with `--update`.
- Preview planned actions safely via `--dry-run`.
- Export machine-readable execution telemetry via `--json-summary`.

## Requirements
- Python 3.x
- `requests` library
- `GitPython` library
- A GitHub Personal Access Token (PAT) via `--token` or `GITHUB_TOKEN`

## Installation & Usage

### 1. Clone the Repository
```bash
git clone https://github.com/Zektopic/clone-github-starred.git
cd clone-github-starred
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Script
Provide a GitHub Personal Access Token (PAT) using `--token` or set `GITHUB_TOKEN` in your environment.

#### To clone starred repositories:
```bash
python github_clone.py --token YOUR_PAT --starred YOUR_USERNAME
```

#### To clone repositories from an organization:
```bash
export GITHUB_TOKEN=YOUR_PAT
python github_clone.py --org ORGANIZATION_NAME
```

#### Optional Arguments:
- `--clone-dir`: Specify a directory to clone the repositories into. Defaults to `repos`.
  ```bash
  python github_clone.py --token YOUR_PAT --starred YOUR_USERNAME --clone-dir my_starred_repos
  ```
- `--update`: Run a fast-forward `git pull --ff-only` on repositories that already exist in `--clone-dir`.
- `--dry-run`: Print planned clone/update actions without modifying local directories.
- `--json-summary PATH`: Write a JSON summary (`total_found`, `cloned`, `updated`, `skipped`, `failed`) for CI or automation pipelines.

## Zektopic SaaS Product Plan & Architecture
Looking at how this CLI scales into **ZekMirror** and the broader **Zektopic** SaaS suite? See [docs/ZEKTOPIC_SAAS_PLAN.md](docs/ZEKTOPIC_SAAS_PLAN.md) for the complete roadmap covering Market Analysis, Product tiers, Website IA, Marketing funnel, WorkFlows, Support SLAs, and multi-tenant cloud Architecture.

## Troubleshooting
- Ensure your PAT has the necessary permissions to read repository data (`--token` or `GITHUB_TOKEN`).
- Verify your network connection if cloning fails.
- Existing repositories are skipped unless `--update` is passed; `--update` uses fast-forward-only pulls to avoid overwriting local changes.

## Contributing
Feel free to submit issues or pull requests to enhance the functionality. Run the unit suite locally before opening a PR:
```bash
python -m unittest discover tests
```

## License
This project is licensed under the MIT License.
