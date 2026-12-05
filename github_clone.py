import argparse
import json
import os
import time

import git
import requests


def get_paged_data(url, headers):
    """Fetch all pages of data from a paginated GitHub API endpoint."""
    repos = []
    while url:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        repos.extend(response.json())

        if 'next' in response.links:
            url = response.links['next']['url']
        else:
            url = None

        # Respect GitHub rate limits before continuing pagination.
        if int(response.headers.get('X-RateLimit-Remaining', 1)) == 0:
            reset_time = int(response.headers.get('X-RateLimit-Reset', 0))
            sleep_duration = max(0, reset_time - time.time())
            print(f"Rate limit exceeded. Waiting for {sleep_duration:.0f} seconds.")
            time.sleep(sleep_duration)

    return repos


def get_starred_repos(username, token):
    """Fetch the list of starred repositories for a given user."""
    url = f'https://api.github.com/users/{username}/starred'
    headers = {'Authorization': f'token {token}'}
    return get_paged_data(url, headers)


def get_org_repos(org, token):
    """Fetch the list of repositories for a given organization."""
    url = f'https://api.github.com/orgs/{org}/repos'
    headers = {'Authorization': f'token {token}'}
    return get_paged_data(url, headers)


def clone_repo(repo_info, clone_dir, update=False, dry_run=False):
    """Clone a repository or optionally fast-forward update an existing clone."""
    repo_name = repo_info['name']
    repo_url = repo_info['clone_url']
    repo_dir = os.path.join(clone_dir, repo_name)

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
        except git.exc.GitCommandError as e:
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
        help='GitHub Personal Access Token (or set GITHUB_TOKEN env var).',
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

    if not dry_run and not os.path.exists(args.clone_dir):
        os.makedirs(args.clone_dir)

    try:
        if args.starred:
            print(f"Fetching starred repositories for {args.starred}...")
            repos = get_starred_repos(args.starred, args.token)
            mode, target = 'starred', args.starred
        else:
            print(f"Fetching repositories for organization {args.org}...")
            repos = get_org_repos(args.org, args.token)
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

    except requests.exceptions.RequestException as e:
        print(f"Error fetching repositories: {e}")


if __name__ == "__main__":
    main()
