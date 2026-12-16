# Copyright 2026, University of Maryland, All Rights Reserved

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
from common import CommonTests, change_dir  # noqa E402
from common import env_root, jupyter_env, jupyter_root  # noqa E402

notebook_dir = os.environ.get(
    'NOTEBOOK_DIR', f"{os.environ['HOME']}/fornax-notebooks")

default_kernel = 'jupyter'


KERNELS = ['irsa-tutorials', 'mast-tutorials', 'py-spherex_sdt']


def test_env_vars():
    assert os.environ['DEFAULT_ENV'] == default_kernel
    assert os.environ['ENV_DIR'] == '/opt/envs'
    assert os.environ['ENV_DIR'] == env_root


def test_base_env():
    CommonTests._test_uv_env_file(jupyter_env, jupyter_root)


def test_kernels():
    """Kernel defnitions should exist"""
    CommonTests.test_kernels_exist(KERNELS)


def test_notebooks_folder():
    assert os.path.exists(notebook_dir)
    assert os.path.exists(f'{notebook_dir}/irsa-tutorials')
    assert os.path.exists(f'{notebook_dir}/mast-tutorials')
    assert os.path.exists(f'{notebook_dir}/heasarc-tutorials')


def test_check_packages():
    for env in ['irsa-tutorials', 'mast-tutorials']:
        CommonTests._test_uv_env_file(env, env_root)
    senv = 'py-spherex_sdt'
    CommonTests._test_conda_env_file(
        senv, f'{env_root}/{senv}/{senv}-lock.yml')


# Directories to test, relative to notebook_dir, and their expected kernel.
# More specific paths override broader ones.
# heasarc notebooks use a kernel from another image and are not tested here.
NOTEBOOK_KERNEL_MAP = {
    'irsa-tutorials': 'irsa-tutorials',
    'irsa-tutorials/spherex/spherex_source_discovery': 'py-spherex_sdt',
    'irsa-tutorials/spherex/spherex_spectrophotometry': 'py-spherex_spt',
    'mast-tutorials': 'mast-tutorials',
}

# Top-level directories to scan (deduplicated from the map keys).
_SCAN_DIRS = sorted(
    {k.split('/')[0] for k in NOTEBOOK_KERNEL_MAP})


def _expected_kernel(rel_path):
    """Return the expected kernel for a notebook path relative to
    notebook_dir, using longest-prefix match against NOTEBOOK_KERNEL_MAP."""
    # Sort longest prefix first so subdirectory rules win.
    for prefix in sorted(NOTEBOOK_KERNEL_MAP,
                         key=len, reverse=True):
        if rel_path == prefix or rel_path.startswith(prefix + '/'):
            return NOTEBOOK_KERNEL_MAP[prefix]
    return None


def test_notebook_kernels():
    """Every notebook in tested directories must use the correct kernel."""
    bad = []
    count = 0
    for top in _SCAN_DIRS:
        search_dir = f'{notebook_dir}/{top}'
        for rel, kernel in CommonTests.find_notebooks(search_dir):
            count += 1
            full_rel = f'{top}/{rel}'
            expected = _expected_kernel(full_rel)
            if kernel != expected:
                bad.append(
                    f"  {full_rel}  ->  '{kernel}'"
                    f" (expected '{expected}')")
    assert count > 0, f"No notebooks found under {notebook_dir}"
    assert not bad, (
        "Notebooks with wrong kernel:\n" + "\n".join(bad)
    )
