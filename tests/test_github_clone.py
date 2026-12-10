import argparse
import json
import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, call, patch

import git

import requests

# Add the root directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from github_clone import DEFAULT_TIMEOUT, clone_repo, get_org_repos, get_paged_data, get_starred_repos, main


class TestGitHubClone(unittest.TestCase):

    @patch('github_clone.requests.get')
    def test_get_paged_data_single_page(self, mock_get):
        mock_response = MagicMock()
        mock_response.json.return_value = [{'name': 'repo1'}, {'name': 'repo2'}]
        mock_response.raise_for_status = MagicMock()
        mock_response.links = {}
        mock_response.headers = {'X-RateLimit-Remaining': '5000', 'X-RateLimit-Reset': '1678886400'}
        mock_get.return_value = mock_response

        repos = get_paged_data('http://example.com/repos', {'Authorization': 'token test'})
        self.assertEqual(len(repos), 2)
        mock_get.assert_called_once_with(
            'http://example.com/repos',
            headers={'Authorization': 'token test'},
            timeout=DEFAULT_TIMEOUT,
        )

    @patch('github_clone.requests.get')
    def test_get_paged_data_multiple_pages(self, mock_get):
        mock_response1 = MagicMock()
        mock_response1.json.return_value = [{'name': 'repo1'}]
        mock_response1.raise_for_status = MagicMock()
        mock_response1.links = {'next': {'url': 'http://example.com/repos?page=2'}}
        mock_response1.headers = {'X-RateLimit-Remaining': '5000', 'X-RateLimit-Reset': '1678886400'}

        mock_response2 = MagicMock()
        mock_response2.json.return_value = [{'name': 'repo2'}]
        mock_response2.raise_for_status = MagicMock()
        mock_response2.links = {}
        mock_response2.headers = {'X-RateLimit-Remaining': '4999', 'X-RateLimit-Reset': '1678886400'}

        mock_get.side_effect = [mock_response1, mock_response2]

        repos = get_paged_data('http://example.com/repos', {'Authorization': 'token test'})
        self.assertEqual(len(repos), 2)
        self.assertEqual(mock_get.call_count, 2)
        mock_get.assert_has_calls([
            call('http://example.com/repos', headers={'Authorization': 'token test'}, timeout=DEFAULT_TIMEOUT),
            call('http://example.com/repos?page=2', headers={'Authorization': 'token test'}, timeout=DEFAULT_TIMEOUT),
        ])

    @patch('github_clone.time.sleep')
    @patch('github_clone.requests.get')
    def test_get_paged_data_rate_limiting(self, mock_get, mock_sleep):
        current_time = 1678886390.0
        reset_time = current_time + 10

        mock_response1 = MagicMock()
        mock_response1.json.return_value = [{'name': 'repo1'}]
        mock_response1.raise_for_status = MagicMock()
        mock_response1.links = {'next': {'url': 'http://example.com/repos?page=2'}}
        mock_response1.headers = {'X-RateLimit-Remaining': '0', 'X-RateLimit-Reset': str(int(reset_time))}

        mock_response2 = MagicMock()
        mock_response2.json.return_value = [{'name': 'repo2'}]
        mock_response2.raise_for_status = MagicMock()
        mock_response2.links = {}
        mock_response2.headers = {'X-RateLimit-Remaining': '5000', 'X-RateLimit-Reset': str(int(reset_time) + 3600)}

        mock_get.side_effect = [mock_response1, mock_response2]

        with patch('time.time', return_value=current_time):
            get_paged_data('http://example.com/repos', {'Authorization': 'token test'})

        mock_sleep.assert_called_once()
        self.assertAlmostEqual(mock_sleep.call_args[0][0], 10, delta=1)

    @patch('github_clone.get_paged_data')
    def test_get_starred_repos(self, mock_get_paged_data):
        get_starred_repos('testuser', 'testtoken')
        mock_get_paged_data.assert_called_with(
            'https://api.github.com/users/testuser/starred',
            {'Authorization': 'token testtoken'}
        )

    @patch('github_clone.get_paged_data')
    def test_get_org_repos(self, mock_get_paged_data):
        get_org_repos('testorg', 'testtoken')
        mock_get_paged_data.assert_called_with(
            'https://api.github.com/orgs/testorg/repos',
            {'Authorization': 'token testtoken'}
        )

    @patch('github_clone.git.Repo.clone_from')
    @patch('github_clone.os.path.exists')
    def test_clone_repo_new(self, mock_exists, mock_clone_from):
        mock_exists.return_value = False
        repo_info = {'name': 'new_repo', 'clone_url': 'http://example.com/new_repo.git'}
        status = clone_repo(repo_info, 'test_dir')
        self.assertEqual(status, 'cloned')
        mock_clone_from.assert_called_with('http://example.com/new_repo.git', os.path.join('test_dir', 'new_repo'))

    @patch('github_clone.git.Repo.clone_from')
    @patch('github_clone.os.path.exists')
    def test_clone_repo_exists(self, mock_exists, mock_clone_from):
        mock_exists.return_value = True
        repo_info = {'name': 'existing_repo', 'clone_url': 'http://example.com/existing_repo.git'}
        status = clone_repo(repo_info, 'test_dir')
        self.assertEqual(status, 'skipped')
        mock_clone_from.assert_not_called()

    @patch('github_clone.git.Repo.clone_from')
    @patch('github_clone.os.path.exists')
    def test_clone_repo_error(self, mock_exists, mock_clone_from):
        mock_exists.return_value = False
        mock_clone_from.side_effect = git.exc.GitCommandError('clone', 'error')
        repo_info = {'name': 'error_repo', 'clone_url': 'http://example.com/error_repo.git'}
        with patch('builtins.print') as mock_print:
            status = clone_repo(repo_info, 'test_dir')
            self.assertEqual(status, 'error')
            self.assertIn("Error cloning error_repo", mock_print.call_args_list[1][0][0])

    @patch('github_clone.git.Repo')
    @patch('github_clone.os.path.exists', return_value=True)
    def test_clone_repo_update_success(self, mock_exists, mock_repo_cls):
        repo_info = {'name': 'existing_repo', 'clone_url': 'http://example.com/existing_repo.git'}
        status = clone_repo(repo_info, 'test_dir', update=True)
        self.assertEqual(status, 'updated')
        mock_repo_cls.assert_called_once_with(os.path.join('test_dir', 'existing_repo'))
        mock_repo_cls.return_value.remotes.origin.pull.assert_called_once_with(ff_only=True)

    @patch('github_clone.git.Repo')
    @patch('github_clone.os.path.exists', return_value=True)
    def test_clone_repo_update_error(self, mock_exists, mock_repo_cls):
        mock_repo_cls.return_value.remotes.origin.pull.side_effect = git.exc.GitCommandError('pull', 'conflict')
        repo_info = {'name': 'broken_repo', 'clone_url': 'http://example.com/broken_repo.git'}
        status = clone_repo(repo_info, 'test_dir', update=True)
        self.assertEqual(status, 'error')

    @patch('github_clone.git.Repo.clone_from')
    @patch('github_clone.os.path.exists', return_value=False)
    def test_clone_repo_dry_run(self, mock_exists, mock_clone_from):
        repo_info = {'name': 'dry_repo', 'clone_url': 'http://example.com/dry_repo.git'}
        status = clone_repo(repo_info, 'test_dir', dry_run=True)
        self.assertEqual(status, 'dry_run')
        mock_clone_from.assert_not_called()

    @patch('github_clone.argparse.ArgumentParser.parse_args')
    @patch('github_clone.get_starred_repos')
    @patch('github_clone.clone_repo')
    @patch('github_clone.os.makedirs')
    @patch('github_clone.os.path.exists', return_value=False)
    def test_main_starred(self, mock_exists, mock_makedirs, mock_clone_repo, mock_get_starred_repos, mock_parse_args):
        mock_parse_args.return_value = argparse.Namespace(
            token='testtoken',
            starred='testuser',
            org=None,
            clone_dir='test_clone_dir'
        )
        mock_get_starred_repos.return_value = [{'name': 'repo1'}, {'name': 'repo2'}]

        main()

        mock_get_starred_repos.assert_called_with('testuser', 'testtoken')
        self.assertEqual(mock_clone_repo.call_count, 2)
        mock_makedirs.assert_called_with('test_clone_dir')

    @patch('github_clone.argparse.ArgumentParser.parse_args')
    @patch('github_clone.get_org_repos')
    @patch('github_clone.clone_repo')
    @patch('github_clone.os.makedirs')
    @patch('github_clone.os.path.exists', return_value=False)
    def test_main_org(self, mock_exists, mock_makedirs, mock_clone_repo, mock_get_org_repos, mock_parse_args):
        mock_parse_args.return_value = argparse.Namespace(
            token='testtoken',
            starred=None,
            org='testorg',
            clone_dir='test_clone_dir'
        )
        mock_get_org_repos.return_value = [{'name': 'repo1'}, {'name': 'repo2'}]

        main()

        mock_get_org_repos.assert_called_with('testorg', 'testtoken')
        self.assertEqual(mock_clone_repo.call_count, 2)
        mock_makedirs.assert_called_with('test_clone_dir')

    @patch('github_clone.get_starred_repos')
    @patch('github_clone.clone_repo')
    def test_main_github_token_env_and_json_summary(self, mock_clone_repo, mock_get_starred_repos):
        mock_get_starred_repos.return_value = [
            {'name': 'repo1', 'clone_url': 'http://example.com/r1.git'},
            {'name': 'repo2', 'clone_url': 'http://example.com/r2.git'},
            {'name': 'repo3', 'clone_url': 'http://example.com/r3.git'},
        ]
        mock_clone_repo.side_effect = ['cloned', 'updated', 'error']

        with tempfile.TemporaryDirectory() as tmpdir:
            summary_path = os.path.join(tmpdir, 'out', 'summary.json')
            clone_dir = os.path.join(tmpdir, 'repos')
            argv = ['github_clone.py', '--starred', 'testuser', '--clone-dir', clone_dir, '--update', '--json-summary', summary_path]
            with patch.dict(os.environ, {'GITHUB_TOKEN': 'envtoken'}, clear=False):
                with patch.object(sys, 'argv', argv):
                    main()

            mock_get_starred_repos.assert_called_with('testuser', 'envtoken')
            with open(summary_path, 'r', encoding='utf-8') as handle:
                data = json.load(handle)

            self.assertEqual(data['mode'], 'starred')
            self.assertEqual(data['target'], 'testuser')
            self.assertEqual(data['total_found'], 3)
            self.assertEqual(data['cloned'], 1)
            self.assertEqual(data['updated'], 1)
            self.assertEqual(data['skipped'], 0)
            self.assertEqual(data['failed'], 1)
            self.assertFalse(data['dry_run'])

    def test_main_missing_token_exits(self):
        env_without_token = {k: v for k, v in os.environ.items() if k != 'GITHUB_TOKEN'}
        with patch.dict(os.environ, env_without_token, clear=True):
            with patch.object(sys, 'argv', ['github_clone.py', '--starred', 'testuser']):
                with patch('sys.stderr'):
                    with self.assertRaises(SystemExit) as ctx:
                        main()
                    self.assertEqual(ctx.exception.code, 2)

    def test_zektopic_saas_plan_doc_exists_and_complete(self):
        doc_path = os.path.abspath(
            os.path.join(os.path.dirname(__file__), '..', 'docs', 'ZEKTOPIC_SAAS_PLAN.md')
        )
        self.assertTrue(os.path.exists(doc_path), f'Missing {doc_path}')
        with open(doc_path, 'r', encoding='utf-8') as handle:
            content = handle.read()
        for section in [
            'Market Analysis',
            'Product',
            'Website',
            'Marketing',
            'WorkFlows',
            'Support',
            'Architecture',
        ]:
            self.assertIn(f'## {section}', content)

    @patch('github_clone.requests.get')
    def test_get_paged_data_rejects_cross_origin_next_link(self, mock_get):
        mock_response = MagicMock()
        mock_response.json.return_value = [{'name': 'repo1'}]
        mock_response.raise_for_status = MagicMock()
        mock_response.links = {'next': {'url': 'https://evil.example.com/steal-token'}}
        mock_response.headers = {'X-RateLimit-Remaining': '5000', 'X-RateLimit-Reset': '1678886400'}
        mock_get.return_value = mock_response

        with self.assertRaises(ValueError):
            get_paged_data('https://api.github.com/users/testuser/starred', {'Authorization': 'token secret'})

    @patch('github_clone.requests.get')
    def test_get_paged_data_rejects_scheme_downgrade_next_link(self, mock_get):
        mock_response = MagicMock()
        mock_response.json.return_value = [{'name': 'repo1'}]
        mock_response.raise_for_status = MagicMock()
        mock_response.links = {'next': {'url': 'http://api.github.com/users/testuser/starred?page=2'}}
        mock_response.headers = {'X-RateLimit-Remaining': '5000', 'X-RateLimit-Reset': '1678886400'}
        mock_get.return_value = mock_response

        with self.assertRaises(ValueError):
            get_paged_data('https://api.github.com/users/testuser/starred', {'Authorization': 'token secret'})

    @patch('github_clone.requests.get')
    def test_get_paged_data_rejects_non_list_json(self, mock_get):
        mock_response = MagicMock()
        mock_response.json.return_value = {'message': 'unexpected object'}
        mock_response.raise_for_status = MagicMock()
        mock_response.links = {}
        mock_response.headers = {}
        mock_get.return_value = mock_response

        with self.assertRaises(ValueError):
            get_paged_data('https://api.github.com/users/testuser/starred', {'Authorization': 'token secret'})

    @patch('github_clone.requests.get')
    def test_get_paged_data_handles_malformed_rate_limit_headers(self, mock_get):
        mock_response = MagicMock()
        mock_response.json.return_value = [{'name': 'repo1'}]
        mock_response.raise_for_status = MagicMock()
        mock_response.links = {}
        mock_response.headers = {'X-RateLimit-Remaining': 'invalid', 'X-RateLimit-Reset': 'nan'}
        mock_get.return_value = mock_response

        repos = get_paged_data('https://api.github.com/users/testuser/starred', {'Authorization': 'token secret'})
        self.assertEqual(len(repos), 1)

    def test_get_starred_and_org_reject_path_injection(self):
        for bad_name in ['', '.', '..', '../admin', 'user/evil', 'user?x=1', '-flag', 'bad user']:
            with self.assertRaises(ValueError):
                get_starred_repos(bad_name, 'token')
            with self.assertRaises(ValueError):
                get_org_repos(bad_name, 'token')

    @patch('github_clone.git.Repo.clone_from')
    def test_clone_repo_rejects_path_traversal_and_unsafe_names(self, mock_clone_from):
        for bad_name in ['', '.', '..', '../outside', 'nested/repo', 'win\\repo', '-upload-pack=evil']:
            status = clone_repo(
                {'name': bad_name, 'clone_url': 'https://github.com/org/repo.git'},
                'test_dir',
            )
            self.assertEqual(status, 'error')
        mock_clone_from.assert_not_called()

    @patch('github_clone.git.Repo.clone_from')
    def test_clone_repo_rejects_unsafe_clone_urls(self, mock_clone_from):
        for bad_url in [
            '',
            'ext::sh -c id% >&2',
            'file:///etc/passwd',
            'fd::1',
            '-u/tmp/evil',
            'ssh://git@github.com/org/repo.git',
        ]:
            status = clone_repo({'name': 'valid_repo', 'clone_url': bad_url}, 'test_dir')
            self.assertEqual(status, 'error')
        mock_clone_from.assert_not_called()

    @patch('github_clone.git.Repo')
    @patch('github_clone.os.path.exists', return_value=True)
    def test_clone_repo_update_invalid_git_repo_returns_error(self, mock_exists, mock_repo_cls):
        mock_repo_cls.side_effect = git.exc.InvalidGitRepositoryError('not a git repo')
        status = clone_repo(
            {'name': 'plain_dir', 'clone_url': 'https://github.com/org/plain_dir.git'},
            'test_dir',
            update=True,
        )
        self.assertEqual(status, 'error')

    @patch('github_clone.get_starred_repos')
    def test_main_request_error_returns_nonzero_and_sanitizes_token(self, mock_get_starred):
        secret_token = 'ghp_super_secret_token_123'
        mock_get_starred.side_effect = requests.exceptions.RequestException(f'Auth failed for {secret_token}')
        with patch.object(sys, 'argv', ['github_clone.py', '--starred', 'testuser', '--token', secret_token, '--dry-run']):
            with patch('builtins.print') as mock_print:
                exit_code = main()
        self.assertEqual(exit_code, 1)
        printed = ' '.join(str(call_args) for call_args in mock_print.call_args_list)
        self.assertNotIn(secret_token, printed)
        self.assertIn('***', printed)

    def test_main_invalid_timeout_exits(self):
        with patch.object(sys, 'argv', ['github_clone.py', '--starred', 'testuser', '--token', 't', '--timeout', '0']):
            with patch('sys.stderr'):
                with self.assertRaises(SystemExit) as ctx:
                    main()
                self.assertEqual(ctx.exception.code, 2)


if __name__ == '__main__':
    unittest.main()
