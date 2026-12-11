# Unit Tests

This directory contains the unit test suite for `clone-github-starred` (`github_clone.py`).

## Framework

The tests use Python's built-in `unittest` and `unittest.mock` modules to simulate GitHub API responses, `GitPython` operations, CLI invocations, and filesystem checks without making live network calls.

## Running the Tests

From the repository root, install dependencies and run:

```bash
pip install -r requirements.txt
python3 -m unittest discover -s tests -v
```

## Test Coverage

`tests/test_github_clone.py` covers:

- **`get_paged_data`**:
  - Single-page and multi-page pagination handling with request timeouts.
  - Rate-limit wait handling (`X-RateLimit-Remaining` / `X-RateLimit-Reset`) and resilience against malformed headers.
  - Rejection of cross-origin or scheme-downgrade `next` pagination links and non-list JSON payloads.
- **`get_starred_repos` & `get_org_repos`**:
  - Endpoint construction and validation against path/query injection in usernames and organization names.
- **`clone_repo`**:
  - Cloning new repositories, skipping existing repositories, `--dry-run`, `--update` fast-forward pulls, and `GitPython` error handling (including non-git directories).
  - Rejection of path traversal in repository names and unsafe clone URL schemes or git option injection.
- **`main` & CLI**:
  - `--starred` and `--org` workflows, `GITHUB_TOKEN` environment fallback, `--json-summary` output, missing token / invalid `--timeout` exit behavior, and token redaction on request errors.
- **Documentation check**:
  - Verifies `docs/ZEKTOPIC_SAAS_PLAN.md` exists and includes all required roadmap sections.
