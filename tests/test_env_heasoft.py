# Copyright 2026, University of Maryland, All Rights Reserved

import sys
import os
import subprocess
import glob
import json

sys.path.insert(0, os.path.dirname(__file__))
from common import CommonTests, change_dir  # noqa E402
from common import env_root, jupyter_env, jupyter_root  # noqa E402

default_kernel = 'heasoft'

KERNELS = ['heasoft']


def test_python_path():
    CommonTests._test_python_path(default_kernel, env_root)


def test_which_python():
    CommonTests._test_which_python(default_kernel, env_root)


def test_env_vars():
    assert os.environ['DEFAULT_ENV'] == default_kernel
    assert os.environ['ENV_DIR'] == '/opt/envs'
    assert os.environ['ENV_DIR'] == env_root


def test_base_env():
    CommonTests._test_uv_env_file(jupyter_env, jupyter_root)


def test_conda_env():
    CommonTests._test_conda_env_file(
        'heasoft', f'{env_root}/heasoft/heasoft-lock.yml')


def test_check_packages():
    import heasoftpy # noqa 401
    import xspec  # noqa 401


def test_fversion():
    subprocess.check_call("fversion")


def test_caldb():
    assert 'CALDB' in os.environ
    assert os.environ['CALDB'] != ''
    assert 'CALDBCONFIG' in os.environ
    assert 'CALDBALIAS' in os.environ


def test_kernels():
    """Kernel defnitions should exist"""
    CommonTests.test_kernels_exist(KERNELS)


def test_data_dir():
    """Check data directories"""
    conda_meta = glob.glob(f'{env_root}/heasoft/conda-meta/heasoft-*.json')
    assert len(conda_meta) == 1
    version = json.load(open(conda_meta[0]))['version']
    support_dir = os.environ['SUPPORT_DATA_DIR']
    assert os.path.exists(f'{support_dir}/heasoft-{version}/refdata')
    assert len(glob.glob(f'{support_dir}/heasoft-{version}/refdata/*')) != 0
    assert os.path.exists(f'{support_dir}/heasoft-{version}/spectral')

    # check for symlinks
    assert os.path.exists(f'{env_root}/heasoft/heasoft/refdata')
    assert os.path.islink(f'{env_root}/heasoft/heasoft/refdata')

    assert os.path.exists(f'{env_root}/heasoft/heasoft/spectral')
    assert os.path.islink(f'{env_root}/heasoft/heasoft/spectral/modelData')


# ------------------------------------- #
# add in some tests for sas, which now
# in the same environment as heasoft.
# ------------------------------------- #

def test_pysas_import():
    import pysas  # noqa E401


def test_sas_version():
    subprocess.check_call(["sas", "--version"])


def test_data_dir_sas():
    """Check data directories"""
    sas_dir = f'{env_root}/heasoft'
    dirname = glob.glob(f'{sas_dir}/xmmsas_*')
    assert len(dirname) == 1
    dirname = dirname[0].split('/')[-1]
    version = dirname.split("_", 1)[1].split("-", 1)[0]
    support_dir = os.environ['SUPPORT_DATA_DIR']
    assert os.path.exists(f'{support_dir}/xmmsas-{version}/data')
    assert len(glob.glob(f'{support_dir}/xmmsas-{version}/data/*')) != 0

    # check for symlinks
    assert os.path.exists(f'{sas_dir}/{dirname}/lib/data')
    assert os.path.islink(f'{sas_dir}/{dirname}/lib/data')


# ----------------------- #
# tests for esas


def test_srctool_version():
    subprocess.check_call(["srctool", "--version"])
