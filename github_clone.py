import argparse
import json
import os
import sys
import time
from urllib.parse import quote, urlparse

import git
import requests

DEFAULT_TIMEOUT = 30
ALLOWED_CLONE_SCHEMES = ('https', 'http')


def _positive_timeout(value):
    """Parse and validate a positive numeric timeout in seconds."""
    try:
        parsed = float(value)
    except (TypeError, ValueError) as exc:
        raise argparse.ArgumentTypeError(f'Timeout must be a positive number, got {value!r}.') from exc
    if parsed <= 0:
        raise argparse.ArgumentTypeError(f'Timeout must be greater than 0, got {value!r}.')
    return parsed


def _parse_non_negative_int(value, default):
    """Safely parse a non-negative integer header value, returning default on error."""
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return default
    return max(0, parsed)


def _sanitize_error_message(message, token=None):
    """Redact any secret token occurrences from error output."""
    text = str(message)
    if token:
        text = text.replace(token, '***')
    return text


def _validate_github_identifier(identifier, label):
    """Validate and URL-encode a GitHub username or organization name."""
    if not isinstance(identifier, str) or not identifier or identifier in ('.', '..'):
        raise ValueError(f'Invalid GitHub {label}: {identifier!r}')
    if identifier.startswith('-') or any(ch in identifier for ch in '/\\?#\x00') or any(ch.isspace() for ch in identifier):
        raise ValueError(f'Invalid GitHub {label}: {identifier!r}')
    return quote(identifier, safe='')


def _validate_pagination_url(next_url, origin_url):
    """Ensure pagination links stay on the same scheme and host to protect tokens."""
    origin_parsed = urlparse(origin_url)
    next_parsed = urlparse(next_url)
    if next_parsed.scheme not in ('https', 'http') or not next_parsed.netloc:
        raise ValueError(f'Invalid pagination URL: {next_url!r}')
    if next_parsed.scheme != origin_parsed.scheme or next_parsed.netloc != origin_parsed.netloc:
        raise ValueError(
            f'Refusing cross-origin or scheme-changing pagination URL: {next_parsed.scheme}://{next_parsed.netloc}'
        )
    return next_url


def _resolve_safe_repo_dir(clone_dir, repo_name):
    """Resolve repository target path and block directory traversal or flag injection."""
    if not isinstance(repo_name, str) or not repo_name or repo_name in ('.', '..'):
        raise ValueError(f'Invalid repository name: {repo_name!r}')
    if repo_name.startswith('-') or any(ch in repo_name for ch in '/\\\x00'):
        raise ValueError(f'Unsafe repository name: {repo_name!r}')

    base_abs = os.path.abspath(clone_dir)
    target_dir = os.path.join(clone_dir, repo_name)
    target_abs = os.path.abspath(target_dir)
    if os.path.commonpath([base_abs, target_abs]) != base_abs or target_abs == base_abs:
        raise ValueError(f'Repository path escapes clone directory: {repo_name!r}')
    return target_dir


def _validate_clone_url(repo_url):
    """Validate repository clone URL scheme and block git option/remote-helper injection."""
    if not isinstance(repo_url, str) or not repo_url or repo_url.startswith('-'):
        raise ValueError(f'Unsafe clone URL: {repo_url!r}')
    parsed = urlparse(repo_url)
    if parsed.scheme not in ALLOWED_CLONE_SCHEMES or not parsed.netloc:
        raise ValueError(f'Unsupported clone URL scheme: {repo_url!r}')
    return repo_url


def get_paged_data(url, headers, timeout=DEFAULT_TIMEOUT):
    """Fetch all pages of data from a paginated GitHub API endpoint."""
    repos = []
    origin_url = url
    while url:
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        page_data = response.json()
        if not isinstance(page_data, list):
            raise ValueError('Expected a JSON list from GitHub API response.')
        repos.extend(page_data)

        if 'next' in response.links and 'url' in response.links['next']:
            url = _validate_pagination_url(response.links['next']['url'], origin_url)
        else:
            url = None

        # Respect GitHub rate limits before continuing pagination.
        remaining = _parse_non_negative_int(response.headers.get('X-RateLimit-Remaining'), 1)
        if remaining == 0:
            reset_time = _parse_non_negative_int(response.headers.get('X-RateLimit-Reset'), 0)
            sleep_duration = max(0, reset_time - time.time())
            print(f"Rate limit exceeded. Waiting for {sleep_duration:.0f} seconds.")
            time.sleep(sleep_duration)

    return repos


def get_starred_repos(username, token, timeout=DEFAULT_TIMEOUT):
    """Fetch the list of starred repositories for a given user."""
    safe_username = _validate_github_identifier(username, 'username')
    url = f'https://api.github.com/users/{safe_username}/starred'
    headers = {'Authorization': f'token {token}'}
    if timeout == DEFAULT_TIMEOUT:
        return get_paged_data(url, headers)
    return get_paged_data(url, headers, timeout=timeout)


def get_org_repos(org, token, timeout=DEFAULT_TIMEOUT):
    """Fetch the list of repositories for a given organization."""
    safe_org = _validate_github_identifier(org, 'organization')
    url = f'https://api.github.com/orgs/{safe_org}/repos'
    headers = {'Authorization': f'token {token}'}
    if timeout == DEFAULT_TIMEOUT:
        return get_paged_data(url, headers)
    return get_paged_data(url, headers, timeout=timeout)


def clone_repo(repo_info, clone_dir, update=False, dry_run=False):
    """Clone a repository or optionally fast-forward update an existing clone."""
    repo_name = repo_info.get('name')
    repo_url = repo_info.get('clone_url')
    try:
        repo_dir = _resolve_safe_repo_dir(clone_dir, repo_name)
        _validate_clone_url(repo_url)
    except ValueError as e:
        print(f"Skipping invalid repository entry ({repo_name!r}): {e}")
        return 'error'

    if not os.path.exists(repo_dir):
        if dry_run:
            print(f'[DRY RUN] Would clone {repo_name} into {repo_dir}')
            return 'dry_run'
        print(f'Cloning {repo_name}...')
        try:
            git.Repo.clone_from(repo_url, repo_dir)
            print(f'Finished cloning {repo_name}')
            return 'cloned'
        except git.exc.GitCommandError as e:
            print(f"Error cloning {repo_name}: {e}")
            return 'error'

    if update:
        if dry_run:
            print(f'[DRY RUN] Would update {repo_name} in {repo_dir}')
            return 'dry_run'
        print(f'Updating {repo_name}...')
        try:
            git.Repo(repo_dir).remotes.origin.pull(ff_only=True)
            print(f'Finished updating {repo_name}')
            return 'updated'
        except (git.exc.GitCommandError, git.exc.InvalidGitRepositoryError, git.exc.NoSuchPathError) as e:
            print(f"Error updating {repo_name}: {e}")
            return 'error'

    print(f'{repo_name} already exists, skipping...')
    return 'skipped'


def write_json_summary(summary_path, summary):
    """Write a machine-readable JSON run summary to summary_path."""
    parent = os.path.dirname(summary_path)
    if parent and not os.path.exists(parent):
        os.makedirs(parent, exist_ok=True)
    with open(summary_path, 'w', encoding='utf-8') as handle:
        json.dump(summary, handle, indent=2)


def build_parser():
    """Construct the CLI argument parser."""
    parser = argparse.ArgumentParser(description='Clone GitHub repositories.')
    parser.add_argument(
        '--token',
        default=os.environ.get('GITHUB_TOKEN'),
        help='GitHub Personal Access Token (prefer GITHUB_TOKEN env var to avoid exposing tokens in process lists).',
    )

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--starred', metavar='USERNAME', help='Clone starred repositories for a user.')
    group.add_argument('--org', metavar='ORG_NAME', help='Clone repositories from an organization.')

    parser.add_argument('--clone-dir', default='repos', help='Directory to clone repositories into.')
    parser.add_argument(
        '--update',
        action='store_true',
        help='Fast-forward pull existing local repositories instead of skipping them.',
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Preview planned clone or update actions without modifying the filesystem.',
    )
    parser.add_argument(
        '--json-summary',
        metavar='PATH',
        default=None,
        help='Optional path to write a JSON summary of processed repositories.',
    )
    parser.add_argument(
        '--timeout',
        type=_positive_timeout,
        default=DEFAULT_TIMEOUT,
        help=f'HTTP request timeout in seconds for GitHub API calls (default: {DEFAULT_TIMEOUT}).',
    )
    return parser


def main():
    """Main entry point to clone or update starred/org GitHub repositories."""
    parser = build_parser()
    args = parser.parse_args()

    if not args.token:
        parser.error('A GitHub token is required via --token or GITHUB_TOKEN environment variable.')

    update = getattr(args, 'update', False)
    dry_run = getattr(args, 'dry_run', False)
    json_summary = getattr(args, 'json_summary', None)
    timeout = getattr(args, 'timeout', DEFAULT_TIMEOUT)

    if not dry_run and not os.path.exists(args.clone_dir):
        os.makedirs(args.clone_dir)

    try:
        if args.starred:
            print(f"Fetching starred repositories for {args.starred}...")
            if timeout == DEFAULT_TIMEOUT:
                repos = get_starred_repos(args.starred, args.token)
            else:
                repos = get_starred_repos(args.starred, args.token, timeout=timeout)
            mode, target = 'starred', args.starred
        else:
            print(f"Fetching repositories for organization {args.org}...")
            if timeout == DEFAULT_TIMEOUT:
                repos = get_org_repos(args.org, args.token)
            else:
                repos = get_org_repos(args.org, args.token, timeout=timeout)
            mode, target = 'org', args.org

        print(f"Found {len(repos)} repositories to clone.")

        counts = {'cloned': 0, 'updated': 0, 'skipped': 0, 'error': 0, 'dry_run': 0}
        for repo in repos:
            if update or dry_run:
                status = clone_repo(repo, args.clone_dir, update=update, dry_run=dry_run)
            else:
                status = clone_repo(repo, args.clone_dir)
            if status in counts:
                counts[status] += 1

        if json_summary:
            write_json_summary(
                json_summary,
                {
                    'mode': mode,
                    'target': target,
                    'total_found': len(repos),
                    'cloned': counts['cloned'],
                    'updated': counts['updated'],
                    'skipped': counts['skipped'],
                    'failed': counts['error'],
                    'dry_run': dry_run,
                },
            )

        print('All repositories have been processed.')
        return 1 if counts['error'] > 0 else 0

    except (requests.exceptions.RequestException, ValueError, OSError) as e:
        print(f"Error fetching repositories: {_sanitize_error_message(e, args.token)}")
        return 1
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
        return 130


if __name__ == "__main__":
    sys.exit(main())
