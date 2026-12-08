# Copyright 2026, University of Maryland, All Rights Reserved

"""Tests for scripts/ami-builder.py — AMI build trigger.

Covers the GitHub API date-tag lookup (get_image_date_tag) and the
main CLI flow: input validation, endpoint posting, and payload structure.
No network calls are made; all HTTP interactions are mocked.
"""

import unittest
from unittest.mock import patch, MagicMock
import sys
import os
import importlib

sys.path.insert(0, f'{os.path.dirname(__file__)}/../scripts/')
ami_builder = importlib.import_module('ami-builder')
get_image_date_tag = ami_builder.get_image_date_tag
main = ami_builder.main


class TestGetImageDateTag(unittest.TestCase):

    @patch.dict(os.environ, {'GITHUB_TOKEN': 'fake-token'})
    @patch('requests.Session')
    def test_happy_path(self, mock_session_cls):
        """Find the correct date tag from a matching version."""
        mock_resp = MagicMock()
        mock_resp.json.return_value = [
            {
                "metadata": {"container": {"tags": ["main", "20261201_1030"]}}
            },
            {
                "metadata": {"container": {"tags": ["other"]}}
            },
        ]
        mock_resp.headers = {}
        mock_session_cls.return_value.get.return_value = mock_resp

        result = get_image_date_tag("fornax-jupyter:main")
        self.assertEqual(result, "20261201_1030")

    @patch.dict(os.environ, {'GITHUB_TOKEN': 'fake-token'})
    @patch('requests.Session')
    def test_pagination(self, mock_session_cls):
        """Follow pagination when first page has no match."""
        mock_resp_page1 = MagicMock()
        mock_resp_page1.json.return_value = [
            {"metadata": {"container": {"tags": ["unrelated"]}}}
        ]
        mock_resp_page1.headers = {
            "Link": '<https://api.github.com/next-page>; rel="next"'
        }

        mock_resp_page2 = MagicMock()
        mock_resp_page2.json.return_value = [
            {"metadata": {"container": {"tags": ["main", "20261205_0900"]}}}
        ]
        mock_resp_page2.headers = {}

        mock_session = MagicMock()
        mock_session.get.side_effect = [mock_resp_page1, mock_resp_page2]
        mock_session_cls.return_value = mock_session

        result = get_image_date_tag("fornax-jupyter:main")
        self.assertEqual(result, "20261205_0900")
        self.assertEqual(mock_session.get.call_count, 2)

    @patch.dict(os.environ, {'GITHUB_TOKEN': 'fake-token'})
    @patch('requests.Session')
    def test_no_match(self, mock_session_cls):
        """Return None when no version has matching tags."""
        mock_resp = MagicMock()
        mock_resp.json.return_value = [
            {"metadata": {"container": {"tags": ["other-tag"]}}}
        ]
        mock_resp.headers = {}
        mock_session_cls.return_value.get.return_value = mock_resp

        result = get_image_date_tag("fornax-jupyter:main")
        self.assertIsNone(result)

    @patch.dict(os.environ, {'GITHUB_TOKEN': 'fake-token'})
    def test_invalid_input(self):
        """Raise ValueError when image string has no colon separator."""
        with self.assertRaises(ValueError):
            get_image_date_tag("fornax-jupyter-no-tag")

    @patch.dict(os.environ, {}, clear=True)
    def test_missing_github_token(self):
        """Raise ValueError when GITHUB_TOKEN is not set."""
        with self.assertRaises(ValueError):
            get_image_date_tag("fornax-jupyter:main")


class TestMain(unittest.TestCase):

    def test_image_without_tag(self):
        """Raise ValueError when an image has no colon."""
        test_args = [
            'ami-builder',
            'fornax-jupyter',
            '--ssm-path', '/ami/path',
            '--endpoint', 'https://example.com/build',
        ]
        with patch('sys.argv', test_args):
            with self.assertRaises(ValueError):
                main()

    @patch.dict(os.environ, {'GITHUB_TOKEN': 'fake-token'})
    @patch('requests.post')
    @patch('requests.Session')
    def test_multiple_endpoints_first_failure_raises(self, mock_session_cls,
                                                     mock_post):
        """Each endpoint's status is checked immediately.

        First endpoint returns 500 — should raise ValueError before
        calling the second endpoint.
        """
        mock_resp = MagicMock()
        mock_resp.json.return_value = [
            {"metadata": {"container": {"tags": ["v1", "20261201_1030"]}}}
        ]
        mock_resp.headers = {}
        mock_session_cls.return_value.get.return_value = mock_resp

        resp_500 = MagicMock(status_code=500, text='error')
        resp_200 = MagicMock(status_code=200, text='ok')
        mock_post.side_effect = [resp_500, resp_200]

        test_args = [
            'ami-builder',
            'fornax-jupyter:v1',
            '--ssm-path', '/ami/path',
            '--endpoint', 'https://ep1.example.com', 'https://ep2.example.com',
        ]
        with patch('sys.argv', test_args):
            with self.assertRaises(ValueError) as ctx:
                main()
            self.assertIn('status 500', str(ctx.exception))
        # Only the first endpoint should have been called
        self.assertEqual(mock_post.call_count, 1)

    @patch.dict(os.environ, {'GITHUB_TOKEN': 'fake-token'})
    @patch('requests.post')
    @patch('requests.Session')
    def test_successful_flow(self, mock_session_cls, mock_post):
        """Verify correct JSON payload is sent to the endpoint."""
        mock_resp = MagicMock()
        mock_resp.json.return_value = [
            {"metadata": {"container": {"tags": ["v1", "20261201_1030"]}}}
        ]
        mock_resp.headers = {}
        mock_session_cls.return_value.get.return_value = mock_resp

        mock_post.return_value = MagicMock(status_code=200, text='ok')

        test_args = [
            'ami-builder',
            'fornax-jupyter:v1',
            '--ssm-path', '/ami/path',
            '--endpoint', 'https://example.com/build',
            '--launch',
        ]
        with patch('sys.argv', test_args):
            main()

        mock_post.assert_called_once()
        _, kwargs = mock_post.call_args
        payload = kwargs['json']
        self.assertIn('images', payload)
        self.assertEqual(payload['images'], ['fornax-jupyter:20261201_1030'])
        self.assertIn('ssm_path', payload)
        self.assertEqual(payload['ssm_path'], '/ami/path')
        self.assertIn('launch', payload)
        self.assertTrue(payload['launch'])

    @patch.dict(os.environ, {'GITHUB_TOKEN': 'fake-token'})
    @patch('requests.post')
    @patch('requests.Session')
    def test_src_dst_params(self, mock_session_cls, mock_post):
        """Verify src and dst appear in the POST payload."""
        mock_resp = MagicMock()
        mock_resp.json.return_value = [
            {"metadata": {"container": {"tags": ["v1", "20261201_1030"]}}}
        ]
        mock_resp.headers = {}
        mock_session_cls.return_value.get.return_value = mock_resp

        mock_post.return_value = MagicMock(status_code=200, text='ok')

        test_args = [
            'ami-builder',
            'fornax-jupyter:v1',
            '--ssm-path', '/ami/path',
            '--endpoint', 'https://example.com/build',
            '--src', '/ami/source',
            '--dst', '/ami/dest',
        ]
        with patch('sys.argv', test_args):
            main()

        _, kwargs = mock_post.call_args
        payload = kwargs['json']
        self.assertEqual(payload['src'], '/ami/source')
        self.assertEqual(payload['dst'], '/ami/dest')


if __name__ == '__main__':
    unittest.main()
