# Copyright 2026, University of Maryland, All Rights Reserved

import sys
import os
import shutil
import subprocess
import tempfile
import pytest
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from common import CommonTests  # noqa E402
from common import env_root, jupyter_env, jupyter_root  # noqa E402


default_kernel = 'jupyter'


def test_python_path():
    CommonTests._test_python_path(default_kernel, jupyter_root)


def test_which_python():
    CommonTests._test_which_python(default_kernel, jupyter_root)


def test_env_file():
    CommonTests._test_uv_env_file(default_kernel, jupyter_root)


def test_env_vars():
    assert os.environ['DEFAULT_ENV'] == default_kernel
    assert os.environ['ENV_DIR'] == '/opt/envs'
    assert os.environ['ENV_DIR'] == env_root


def test_dirs_exis():
    for dir_name in ['NOTEBOOK_DIR', 'LOCK_DIR', 'ENV_DIR']:
        if not os.path.exists(os.environ[dir_name]):
            pytest.fail(f'{dir_name}={os.environ[dir_name]} does not exist')


def test_scripts_exist():
    for script in [
        'apt-install.sh', 'clone-notebooks.sh',
        'link-notebooks.sh', 'map-data.sh', 'setup-conda-env',
        'setup-pip-env',
        'before-notebook.d/10activate-env.sh',
        'before-notebook.d/20link-notebooks.sh'
    ]:
        if not os.path.exists(f'/usr/local/bin/{script}'):
            pytest.fail(f'script={script} does not exist in /usr/local/bin')


def test_base_env():
    CommonTests._test_uv_env_file(jupyter_env, jupyter_root)


def test_base_tools_exist():
    for tool in ['jq', 'git']:
        if not shutil.which(tool):
            pytest.fail(f'base tool {tool} cannot run')


def test_build_version():
    file = f'{os.environ["LOCK_DIR"]}/build-fornax-base'
    if not os.path.exists(file):
        pytest.fail(f'Missing build version {file}')


def test_support_data_dirs():
    for dir_name in ['SUPPORT_DATA_DIR', 'SUPPORT_DATA_MOUNT']:
        assert dir_name in os.environ, f'{dir_name} not set in environment'

    data_dir = Path(os.environ['SUPPORT_DATA_DIR'])
    mount_dir = Path(os.environ['SUPPORT_DATA_MOUNT'])

    assert mount_dir.exists()
    assert data_dir.exists()
    assert data_dir.is_symlink()
    assert data_dir.resolve() == mount_dir


def test_setup_pip_env_no_files():
    tmpdir = tempfile.mkdtemp()
    try:
        result = subprocess.run(
            ['setup-pip-env'], capture_output=True, text=True, cwd=tmpdir
        )
        assert result.returncode == 0
        assert 'No requirements' in result.stdout
    finally:
        shutil.rmtree(tmpdir)


def test_setup_pip_env_unknown_arg():
    tmpdir = tempfile.mkdtemp()
    try:
        result = subprocess.run(
            ['setup-pip-env', '--bogus'], capture_output=True,
            text=True, cwd=tmpdir
        )
        assert result.returncode != 0
        assert 'Unknown argument' in result.stdout
    finally:
        shutil.rmtree(tmpdir)


def test_setup_pip_env_env_exists():
    env_dir = os.environ.get('ENV_DIR', '/opt/envs')
    env_name = '_test_exists_pip'
    tmpdir = tempfile.mkdtemp()
    env_path = os.path.join(env_dir, env_name)
    try:
        with open(os.path.join(tmpdir, f'requirements-{env_name}.txt'),
                  'w') as f:
            f.write('pip\n')
        os.makedirs(env_path, exist_ok=True)
        result = subprocess.run(
            ['setup-pip-env'], input='y\n',
            capture_output=True, text=True, cwd=tmpdir
        )
        assert result.returncode != 0
        assert 'ERROR' in result.stdout or 'ERROR' in result.stderr
    finally:
        if os.path.exists(env_path):
            shutil.rmtree(env_path)
        shutil.rmtree(tmpdir)


def test_setup_conda_env_no_files():
    tmpdir = tempfile.mkdtemp()
    try:
        result = subprocess.run(
            ['setup-conda-env'], capture_output=True, text=True, cwd=tmpdir
        )
        assert result.returncode == 0
        assert 'No conda' in result.stdout
    finally:
        shutil.rmtree(tmpdir)


def test_setup_conda_env_unknown_arg():
    tmpdir = tempfile.mkdtemp()
    try:
        result = subprocess.run(
            ['setup-conda-env', '--bogus'], capture_output=True,
            text=True, cwd=tmpdir
        )
        assert result.returncode != 0
        assert 'Unknown argument' in result.stdout
    finally:
        shutil.rmtree(tmpdir)


def test_setup_conda_env_env_exists():
    env_dir = os.environ.get('ENV_DIR', '/opt/envs')
    env_name = '_test_exists_conda'
    tmpdir = tempfile.mkdtemp()
    env_path = os.path.join(env_dir, env_name)
    try:
        with open(os.path.join(tmpdir, f'conda-{env_name}.yml'), 'w') as f:
            f.write(f'name: {env_name}\ndependencies:\n  - pip\n')
        os.makedirs(env_path, exist_ok=True)
        result = subprocess.run(
            ['setup-conda-env'], input='y\n',
            capture_output=True, text=True, cwd=tmpdir
        )
        assert result.returncode != 0
        assert 'ERROR' in result.stdout or 'ERROR' in result.stderr
    finally:
        if os.path.exists(env_path):
            shutil.rmtree(env_path)
        shutil.rmtree(tmpdir)
