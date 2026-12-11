# Copyright 2026, University of Maryland, All Rights Reserved

import sys
import subprocess
import os
import json
import re
import glob as globmod

import pytest
import yaml
from pathlib import Path
import contextlib

env_root = os.environ.get('ENV_DIR', '/opt/envs')
jupyter_env = 'jupyter'
jupyter_root = '/opt'


class CommonTests:

    @staticmethod
    def run_cmd(command, env=None, **runargs):
        """Run shell command"""
        result = subprocess.run(command, shell=True, check=False, text=True,
                                capture_output=True, env=env, **runargs)
        if result.returncode != 0:
            sep = '\n' + ('+'*20) + '\n'
            raise RuntimeError(
                (f'*** ERROR running: {command}' + sep + result.stdout
                 + sep + result.stderr)
            )
        return result

    @staticmethod
    def _test_python_path(env, root):
        version = f'{sys.version_info.major}.{sys.version_info.minor}'
        # We use resolve here to account for symlinked environments (for instance,
        #  the esassdr1 environment is a thin wrapper over the heasoft environment).
        resolved_executable = Path(sys.executable).resolve()

        expected_paths = [
            Path(f'{root}/{env}/bin/python').resolve(),
            Path(f'{root}/{env}/bin/python{sys.version_info.major}').resolve(),
            Path(f'{root}/{env}/bin/python{version}').resolve()
        ]

        assert resolved_executable in expected_paths

    @staticmethod
    def _test_which_python(env, root):
        path = CommonTests.run_cmd('which python')
        assert (
            Path(path.stdout.strip()) ==
            Path(f'{root}/{env}/bin/python')
        )

    @staticmethod
    def _test_uv_env_file(uvenv, root):
        env = {'VIRTUAL_ENV': f'{root}/{uvenv}'}
        txt_file = f'/tmp/tmp_{uvenv}.txt'
        result = CommonTests.run_cmd(
            f'uv pip list --format=freeze > {txt_file}', env=env)
        diff_cmd = (
            f'diff {txt_file} {root}/{uvenv}/requirements-{uvenv}.txt')
        result = CommonTests.run_cmd(diff_cmd)
        assert result.stdout == ''
        assert result.stderr == ''

    @staticmethod
    def _test_conda_env_file(env, ref_yml):
        result = CommonTests.run_cmd(
            f'micromamba env export -p {env_root}/{env}')
        lines = []
        include = False
        for line in result.stdout.split('\n'):
            if "name:" in line:
                include = True
            if include:
                lines.append(line)
        with open(f"/tmp/tmp-{env}-lock.yml", "w") as fp:
            fp.write("\n".join(lines))
        diff_cmd = (
            f'diff /tmp/tmp-{env}-lock.yml {ref_yml}'
        )
        result = CommonTests.run_cmd(diff_cmd)
        assert result.stdout == ''
        assert result.stderr == ''

    @staticmethod
    def test_kernels_exist(kernels):
        """Kernel defnitions should exist"""
        for kernel in kernels:
            path = (f"{jupyter_root}/{jupyter_env}/share/jupyter/"
                    f"kernels/{kernel}")
            if not os.path.exists(path):
                pytest.fail(f'Kernel={kernel} missing in {path}')

    @staticmethod
    def _get_kernel_from_ipynb(path):
        """Extract kernel name from an .ipynb notebook."""
        with open(path) as fp:
            nb = json.load(fp)
        return nb.get('metadata', {}).get('kernelspec', {}).get('name')

    @staticmethod
    def _get_kernel_from_md(path):
        """Extract kernel name from a jupytext .md notebook's YAML
        front matter."""
        with open(path) as fp:
            content = fp.read()
        match = re.match(r'^---\n(.*?\n)---', content, re.DOTALL)
        if not match:
            return None
        front = yaml.safe_load(match.group(1))
        if not isinstance(front, dict):
            return None
        jupyter = front.get('jupyter', front.get('jupytext', {}))
        ks = jupyter.get('kernelspec', front.get('kernelspec', {}))
        return ks.get('name') if isinstance(ks, dict) else None

    @staticmethod
    def find_notebooks(search_dir):
        """Return list of (relative_path, kernel_name) for all notebooks
        under search_dir."""
        notebooks = []
        for ext, extractor in [
            ('ipynb', CommonTests._get_kernel_from_ipynb),
            ('md', CommonTests._get_kernel_from_md),
        ]:
            for path in globmod.glob(
                    f'{search_dir}/**/*.{ext}', recursive=True):
                kernel = extractor(path)
                if kernel is not None:
                    rel = os.path.relpath(path, search_dir)
                    notebooks.append((rel, kernel))
        return notebooks

    @staticmethod
    def test_notebook_kernels(search_dir, expected_kernel):
        """Assert every notebook under search_dir references
        expected_kernel."""
        notebooks = CommonTests.find_notebooks(search_dir)
        assert len(notebooks) > 0, (
            f"No notebooks found under {search_dir}")

        bad = []
        for rel_path, kernel in notebooks:
            if kernel != expected_kernel:
                bad.append(f"  {rel_path}  ->  kernel '{kernel}'")
        assert not bad, (
            f"Notebooks must use kernel '{expected_kernel}', but found "
            "mismatches:\n" + "\n".join(bad)
        )


@contextlib.contextmanager
def change_dir(destination):
    """A context manager to change the current working directory."""
    try:
        current_dir = os.getcwd()
        os.chdir(destination)
        yield
    finally:
        os.chdir(current_dir)
