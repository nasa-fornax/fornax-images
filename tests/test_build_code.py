# Copyright 2026, University of Maryland, All Rights Reserved

import unittest
from unittest.mock import patch, MagicMock, call
from argparse import Namespace
import sys
import os
import io
from contextlib import redirect_stdout


sys.path.insert(0, f'{os.path.dirname(__file__)}/../scripts/')
from build import (Builder, DEFAULT_REPO,  # noqa: E402
                   IMAGE_ORDER, SOFTWARE_IMAGES, COMMON_FILES)

import importlib.util  # noqa: E402
import types  # noqa: E402
import tempfile  # noqa: E402

# Import _extract_env_vars from test_fornax_jupyter without triggering
# container-only imports (test_fornax_nb)
_fake_nb = types.ModuleType('test_fornax_nb')
_fake_nb.notebook_dir = '/fake'
sys.modules['test_fornax_nb'] = _fake_nb
_spec = importlib.util.spec_from_file_location(
    'test_fornax_jupyter',
    os.path.join(os.path.dirname(__file__), 'test_fornax_jupyter.py')
)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
_extract_env_vars = _mod._extract_env_vars


class TestBuilder(unittest.TestCase):

    def setUp(self):
        """Set up default arguments for each test."""
        self.default_args = Namespace(
            dryrun=False,
            debug=False,
            images=['fornax-main'],
            tag='test-tag',
            build=False,
            push=False,
            retag=None,
            ecr=None,
            extra_args=None,
            build_vars=None,
            export_locks=False,
            list_envs=False,
            repo=None
        )

    def test_initialization(self):
        """Test if the builder initializes defaults correctly."""
        builder = Builder(self.default_args)
        self.assertEqual(builder.repo, DEFAULT_REPO)
        self.assertEqual(builder.tag, 'test-tag')
        self.assertFalse(builder.dryrun)

    @patch('build.subprocess.run')
    def test_run(self, mock_subprocess_run):
        """Test the run method."""
        builder = Builder(self.default_args)
        builder.run("docker --version", timeout=10)

        # Verify subprocess.run was called with the right arguments
        mock_subprocess_run.assert_called_once_with(
            "docker --version",
            shell=True,
            check=True,
            text=True,
            timeout=10
        )

    def test_check_input_missing_images(self):
        """Test validation fails when build is requested but no
        images are provided."""

        self.default_args.images = None

        # build
        self.default_args.build = True
        builder = Builder(self.default_args)
        with self.assertRaises(ValueError) as context:
            builder.check_input()
        self.assertTrue("No images passed" in str(context.exception))
        self.default_args.build = False

        # push
        self.default_args.push = True
        builder = Builder(self.default_args)
        with self.assertRaises(ValueError) as context:
            builder.check_input()
        self.assertTrue("No images passed" in str(context.exception))
        self.default_args.push = False

        # export-locks
        self.default_args.export_locks = True
        builder = Builder(self.default_args)
        with self.assertRaises(ValueError) as context:
            builder.check_input()
        self.assertTrue("No images passed" in str(context.exception))
        self.default_args.export_locks = None

    @patch('build.Builder.run')
    def test_check_input_gets_git_branch(self, mock_run):
        """Test that missing tag attempts to fetch from git."""
        self.default_args.build = True
        self.default_args.tag = None
        builder = Builder(self.default_args)

        # Mock the stdout of the git command
        mock_result = MagicMock()
        mock_result.stdout = "main-branch\n"
        mock_run.return_value = mock_result

        builder.check_input()

        # Assert git branch was checked and tag was updated
        mock_run.assert_called_once_with(
            'git branch --show-current', 100, capture_output=True)
        self.assertEqual(builder.tag, 'main-branch')

    def test_check_input_retag(self):
        """Test retag in check_input."""
        self.default_args.retag = ''
        builder = Builder(self.default_args)
        with self.assertRaises(ValueError) as context:
            builder.check_input()
        self.assertTrue("--retag expects a list" in str(context.exception))

    def test_check_input_ecr(self):
        """Test ecr in check_input."""
        # not a list
        self.default_args.ecr = ''
        builder = Builder(self.default_args)
        with self.assertRaises(ValueError) as context:
            builder.check_input()
        self.assertTrue("--ecr expects a list" in str(context.exception))

        # not url
        self.default_args.ecr = ['not-url']
        builder = Builder(self.default_args)
        with self.assertRaises(ValueError) as context:
            builder.check_input()
        self.assertTrue(
            "--ecr expects url endpoints" in str(context.exception))

    def test_check_input_build_vars(self):
        """Test --build-vars in check_input."""
        self.default_args.build_vars = ''
        builder = Builder(self.default_args)
        builder.check_input()
        self.assertEqual(builder.build_vars, [])

        # check wrong format
        wrong_format = ['var1', 'var1 = 23 var2=1']
        for wrong in wrong_format:
            self.default_args.build_vars = wrong
            builder = Builder(self.default_args)
            with self.assertRaises(ValueError) as context:
                builder.check_input()
            self.assertTrue(
                "--build-var expects" in str(context.exception))

    def test_get_full_tag(self):
        """Test getting full tag."""
        builder = Builder(self.default_args)
        full_tag = builder.get_full_tag('fornax-main', 'dev')
        self.assertEqual(full_tag, f"{DEFAULT_REPO}/fornax-main:dev")

        # Test failure on invalid tag format
        with self.assertRaises(ValueError):
            builder.get_full_tag('fornax-main', 'invalid:tag')

    @patch('build.Builder.run')
    def test_list_envs(self, mock_run):
        """Test print envs."""
        self.default_args.list_envs = True
        tag = 'dev'
        self.default_args.tag = tag
        builder = Builder(self.default_args)

        # capture the printed text
        fp = io.StringIO()
        with redirect_stdout(fp):
            builder.run_with_args()
        msg = fp.getvalue().strip()
        expected = ' '.join([f'{im}:{tag}' for im in SOFTWARE_IMAGES])
        assert msg == expected

    @patch('build.Builder.run')
    def test_do_export_locks(self, mock_run):
        """Test docker build command generation."""
        self.default_args.export_locks = True
        self.default_args.images = ['env-assets', 'fornax-jupyter', 'fornax-2']

        id = 'id-1234'
        mock_run.return_value.stdout = f'{id}\n'

        builder = Builder(self.default_args)

        builder.do_export_locks()

        # call run 4 times,
        # create container and export for both env-assets and fornax-jupyter
        self.assertEqual(mock_run.call_count, 4)

        def full_tag(image):
            return f'{DEFAULT_REPO}/{image}:{self.default_args.tag}'

        expected_calls = [
            call(f"docker create {full_tag('env-assets')} /bin/true",
                 1000, capture_output=True),
            call(f"docker cp {id}:/locks locks", 1000),
            call(f"docker create {full_tag('fornax-jupyter')} /bin/true",
                 1000, capture_output=True),
            call(f"docker cp {id}:/opt/jupyter/requirements-jupyter.txt locks",
                 1000),
        ]
        mock_run.assert_has_calls(expected_calls, any_order=False)

    @patch('build.Builder.run')
    @patch('build.Builder.copy_common_files')
    def test_do_build(self, mock_copy, mock_run):
        """Test docker build command generation."""
        self.default_args.build = True
        self.default_args.images = ['fornax-jupyter']
        self.default_args.build_vars = ['TEST_VAR=123']
        self.default_args.extra_args = ['--network=host']

        builder = Builder(self.default_args)
        time_tag = "20260512_1200"

        builder.do_build(time_tag)

        # Verify common files were copied and kernels were extracted
        mock_copy.assert_called_with('fornax-jupyter')

        # Verify the generated docker build command
        # You can inspect the arguments passed to 'run'
        called_args = mock_run.call_args_list[0][0][0]
        self.assertIn("docker build", called_args)
        self.assertIn("--platform=linux/amd64", called_args)
        self.assertIn("--build-arg TEST_VAR=123", called_args)
        self.assertIn("--network=host", called_args)
        self.assertIn(
            f"--tag {DEFAULT_REPO}/fornax-jupyter:test-tag", called_args)
        self.assertIn(
            f"--tag {DEFAULT_REPO}/fornax-jupyter:{time_tag}", called_args)

    @patch('build.Builder.run')
    @patch('build.Builder.copy_common_files')
    def test_build_version(self, mock_copy, mock_run):
        """Test BUILD_VERSION is separate for each image."""
        self.default_args.build = True
        images = ['fornax-base', 'fornax-main']
        self.default_args.images = images
        self.default_args.build_vars = ['TEST_VAR=123']

        builder = Builder(self.default_args)
        time_tag = "20260512_1200"

        builder.do_build(time_tag)

        # Verify the generated docker build command
        # You can inspect the arguments passed to 'run'
        for idx in [0, 1]:
            called_args = mock_run.call_args_list[idx][0][0]
            im = images[idx]
            self.assertIn("docker build", called_args)
            self.assertIn("--build-arg TEST_VAR=123", called_args)
            self.assertIn(f"--build-arg BUILD_VERSION={im}:{time_tag}",
                          called_args)
            self.assertIn(
                f"--tag {DEFAULT_REPO}/{im}:test-tag", called_args)
            self.assertIn(
                f"--tag {DEFAULT_REPO}/{im}:{time_tag}", called_args)

    @patch('build.Builder.run')
    def test_do_push(self, mock_run):
        """Test docker push command generation."""
        self.default_args.push = True
        self.default_args.images = ['fornax-main']

        builder = Builder(self.default_args)

        builder.do_push()
        mock_run.assert_called_once()

        # Verify the generated docker build command
        # You can inspect the arguments passed to 'run'
        called_args = mock_run.call_args_list[0][0][0]
        self.assertIn("docker push", called_args)
        self.assertIn(
            f"{DEFAULT_REPO}/{self.default_args.images[0]}:test-tag",
            called_args
        )

    @patch('build.Builder.run')
    def test_do_retag(self, mock_run):
        """Test docker retag command generation."""
        self.default_args.retag = ['main', 'stable']
        self.default_args.images = ['fornax-main']

        builder = Builder(self.default_args)

        builder.do_retag()
        # we expect 5 calls: 1 pull, and 1-tag, 1-push for each tag.
        self.assertEqual(mock_run.call_count, 5)

        expected_calls = [
            call('docker pull ghcr.io/nasa-fornax/fornax-images/fornax-main:test-tag', timeout=3000),  # noqa E501
            call('docker tag ghcr.io/nasa-fornax/fornax-images/fornax-main:test-tag ghcr.io/nasa-fornax/fornax-images/fornax-main:main', timeout=1000),  # noqa E501
            call('docker push ghcr.io/nasa-fornax/fornax-images/fornax-main:main', timeout=3000),  # noqa E501
            call('docker tag ghcr.io/nasa-fornax/fornax-images/fornax-main:test-tag ghcr.io/nasa-fornax/fornax-images/fornax-main:stable', timeout=1000),  # noqa E501
            call('docker push ghcr.io/nasa-fornax/fornax-images/fornax-main:stable', timeout=3000)  # noqa E501
        ]
        mock_run.assert_has_calls(expected_calls, any_order=False)

    @patch('build.Builder.run')
    def test_do_retag_no_image(self, mock_run):
        """Test docker retag command when no image is passed."""
        self.default_args.retag = ['main']
        self.default_args.images = None

        builder = Builder(self.default_args)

        builder.do_retag()
        # expect 3 x nimages: (1 pull, and 1-tag, 1-push) for each image
        self.assertEqual(mock_run.call_count, (len(IMAGE_ORDER))*3)

        expected_calls = []
        for im in [_im for _im in IMAGE_ORDER]:
            expected_calls += [
                call(f'docker pull ghcr.io/nasa-fornax/fornax-images/{im}:test-tag', timeout=3000),  # noqa E501
                call(f'docker tag ghcr.io/nasa-fornax/fornax-images/{im}:test-tag ghcr.io/nasa-fornax/fornax-images/{im}:main', timeout=1000),  # noqa E501
                call(f'docker push ghcr.io/nasa-fornax/fornax-images/{im}:main', timeout=3000),  # noqa E501
            ]
        mock_run.assert_has_calls(expected_calls, any_order=False)

    @patch('build.urllib.request.urlopen')
    def test_do_ecr(self, mock_urlopen):
        """Test triggering ECR endpoint."""
        self.default_args.ecr = ['https://fake.endpoint.com']
        self.default_args.images = ['fornax-jupyter']
        builder = Builder(self.default_args)

        # Setup mock response
        mock_resp = MagicMock()
        mock_resp.status = 200
        mock_resp.read.return_value = b"Success"
        mock_urlopen.return_value = mock_resp

        builder.do_ecr()

        # Verify urlopen was called
        mock_urlopen.assert_called_once()
        called_request = mock_urlopen.call_args[0][0]
        self.assertEqual(
            called_request.full_url,
            f"{self.default_args.ecr[0]}?image=fornax-jupyter&tag=test-tag"
        )

    @patch('build.urllib.request.urlopen')
    @patch('build.Builder.run')
    def test_release(self, mock_run, mock_urlopen):
        """Test release flow; retag, ecr but no build."""
        self.default_args.retag = ['main']
        self.default_args.ecr = ['https://fake.endpoint.com']
        self.default_args.images = None

        mock_resp = MagicMock()
        mock_resp.status = 200
        mock_resp.read.return_value = b"Success"
        mock_urlopen.return_value = mock_resp

        builder = Builder(self.default_args)
        builder.run_with_args()
        # 12 calls from retag: (1 pull, and 1-tag, 1-push) for each image
        self.assertEqual(mock_run.call_count, 3 * len(IMAGE_ORDER))

        expected_calls = []
        for im in [_im for _im in IMAGE_ORDER]:
            expected_calls += [
                call(f'docker pull ghcr.io/nasa-fornax/fornax-images/{im}:test-tag', timeout=3000),  # noqa E501
                call(f'docker tag ghcr.io/nasa-fornax/fornax-images/{im}:test-tag ghcr.io/nasa-fornax/fornax-images/{im}:main', timeout=1000),  # noqa E501
                call(f'docker push ghcr.io/nasa-fornax/fornax-images/{im}:main', timeout=3000),  # noqa E501
            ]
        mock_run.assert_has_calls(expected_calls, any_order=False)

        # we also expect ecr to be called
        # Verify urlopen was called twice, 1 for original tag
        # and 1 for new tag
        self.assertEqual(mock_urlopen.call_count, 2)
        called_request = mock_urlopen.call_args_list[0][0][0]
        self.assertEqual(
            called_request.full_url,
            f"{self.default_args.ecr[0]}?image=fornax-jupyter&tag=test-tag"
        )
        called_request = mock_urlopen.call_args_list[1][0][0]
        self.assertEqual(
            called_request.full_url,
            f"{self.default_args.ecr[0]}?image=fornax-jupyter&tag=main"
        )

    @patch('build.shutil.copy')
    @patch('build.os.path.exists', return_value=True)
    def test_copy_common_files(self, mock_exists, mock_copy):
        """Test copy_common_files copies for fornax-jupyter only."""
        builder = Builder(self.default_args)

        builder.copy_common_files('fornax-jupyter')
        self.assertEqual(mock_copy.call_count, len(COMMON_FILES))
        for f in COMMON_FILES:
            mock_copy.assert_any_call(f, os.path.join('fornax-jupyter', f))

        mock_copy.reset_mock()
        builder.copy_common_files('fornax-base')
        mock_copy.assert_not_called()

    @patch('build.Builder.run')
    @patch('build.Builder.copy_common_files')
    def test_do_build_calls_copy_common_for_jupyter(
            self, mock_copy, mock_run):
        """Test do_build calls copy_common_files and cleans kernels
        for fornax-jupyter."""
        self.default_args.build = True
        self.default_args.images = ['fornax-jupyter']
        self.default_args.build_vars = []
        builder = Builder(self.default_args)

        builder.do_build('20260101_0000')

        mock_copy.assert_called_with('fornax-jupyter')

        cleanup_calls = [
            c for c in mock_run.call_args_list
            if 'rm -rf fornax-jupyter/kernels' in str(c)
        ]
        self.assertEqual(len(cleanup_calls), 1)

    @patch('build.Builder.run')
    @patch('build.Builder.copy_common_files')
    def test_do_build_does_not_copy_common_for_non_jupyter(
            self, mock_copy, mock_run):
        """Test do_build does not call copy_common_files for non-jupyter."""
        self.default_args.build = True
        self.default_args.images = ['fornax-base']
        self.default_args.build_vars = []
        builder = Builder(self.default_args)

        builder.do_build('20260101_0000')

        mock_copy.assert_not_called()

    @patch('build.Builder.run')
    def test_do_export_locks_skips_non_matching(self, mock_run):
        """Test do_export_locks skips images that aren't env-assets
        or fornax-jupyter."""
        self.default_args.export_locks = True
        self.default_args.images = ['fornax-main']
        builder = Builder(self.default_args)

        builder.do_export_locks()

        mock_run.assert_not_called()

    @patch('build.Builder.run')
    def test_do_retag_no_images_retags_all(self, mock_run):
        """Test do_retag with empty images list retags all IMAGE_ORDER."""
        self.default_args.retag = ['stable']
        self.default_args.images = []
        builder = Builder(self.default_args)

        builder.do_retag()

        # pull + tag + push per image
        self.assertEqual(mock_run.call_count, 3 * len(IMAGE_ORDER))

    def test_check_input_build_vars_empty_name_or_value(self):
        """Test that build-vars with empty name or value raises."""
        for bad_var in ['=value', 'name=']:
            self.default_args.build_vars = bad_var
            builder = Builder(self.default_args)
            with self.assertRaises(ValueError):
                builder.check_input()

    def test_check_input_ecr_valid(self):
        """Test that a valid https ECR endpoint passes validation."""
        self.default_args.ecr = ['https://valid.endpoint.com']
        builder = Builder(self.default_args)
        builder.check_input()

    @patch('build.urllib.request.urlopen')
    def test_do_ecr_no_matching_images(self, mock_urlopen):
        """Test do_ecr with non-ecr image does nothing."""
        self.default_args.ecr = ['https://fake.endpoint.com']
        self.default_args.images = ['fornax-base']
        self.default_args.retag = None
        builder = Builder(self.default_args)

        builder.do_ecr()

        mock_urlopen.assert_not_called()

    @patch('build.urllib.request.urlopen')
    def test_do_ecr_404_handled(self, mock_urlopen):
        """Test do_ecr handles 404 gracefully without raising."""
        self.default_args.ecr = ['https://fake.endpoint.com']
        self.default_args.images = ['fornax-jupyter']
        builder = Builder(self.default_args)

        import urllib.error
        mock_urlopen.side_effect = urllib.error.HTTPError(
            url='https://fake.endpoint.com',
            code=404,
            msg='Not Found',
            hdrs={},
            fp=None
        )

        builder.do_ecr()


class TestExtractEnvVars(unittest.TestCase):

    def _write_dockerfile(self, content):
        """Write content to a temp file and return its path."""
        f = tempfile.NamedTemporaryFile(
            mode='w', suffix='.Dockerfile', delete=False)
        f.write(content)
        f.close()
        return f.name

    def tearDown(self):
        pass

    def test_simple_key_value(self):
        path = self._write_dockerfile('ENV FOO=bar\n')
        try:
            result = _extract_env_vars(path)
            self.assertEqual(result, {'FOO': 'bar'})
        finally:
            os.unlink(path)

    def test_multiple_key_values(self):
        path = self._write_dockerfile('ENV FOO=bar BAZ=qux\n')
        try:
            result = _extract_env_vars(path)
            self.assertEqual(result, {'FOO': 'bar', 'BAZ': 'qux'})
        finally:
            os.unlink(path)

    def test_legacy_format(self):
        path = self._write_dockerfile('ENV FOO bar baz\n')
        try:
            result = _extract_env_vars(path)
            self.assertEqual(result, {'FOO': 'bar baz'})
        finally:
            os.unlink(path)

    def test_quoted_value(self):
        path = self._write_dockerfile('ENV FOO="hello world"\n')
        try:
            result = _extract_env_vars(path)
            self.assertEqual(result, {'FOO': 'hello world'})
        finally:
            os.unlink(path)

    def test_multiline_continuation(self):
        path = self._write_dockerfile('ENV FOO=bar \\\n    BAZ=qux\n')
        try:
            result = _extract_env_vars(path)
            self.assertEqual(result, {'FOO': 'bar', 'BAZ': 'qux'})
        finally:
            os.unlink(path)

    def test_ignores_comments_and_non_env(self):
        content = '# comment\nRUN echo hello\nENV FOO=bar\n'
        path = self._write_dockerfile(content)
        try:
            result = _extract_env_vars(path)
            self.assertEqual(result, {'FOO': 'bar'})
        finally:
            os.unlink(path)

    def test_empty_legacy_value(self):
        path = self._write_dockerfile('ENV FOO\n')
        try:
            result = _extract_env_vars(path)
            self.assertEqual(result, {'FOO': ''})
        finally:
            os.unlink(path)
