# Copyright 2026, University of Maryland, All Rights Reserved

import unittest
import importlib
import sys
import os
import tempfile
import shutil


sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
locks_index = importlib.import_module('locks-index')
generate_index = locks_index.generate_index


class TestLocksIndex(unittest.TestCase):

    def setUp(self):
        self.orig_dir = os.getcwd()
        self.tmp_dir = tempfile.mkdtemp()
        locks_dir = os.path.join(self.tmp_dir, 'locks')
        os.makedirs(locks_dir)

        files = [
            'heasoft-lock.yml',
            'Project.toml.txt',
            'requirements-py-core.txt',
            'requirements-fermi-gbm.txt',
            'build-fornax-base',
            'something-else.dat',
            'index.html',
        ]
        for f in files:
            open(os.path.join(locks_dir, f), 'w').close()

        os.chdir(self.tmp_dir)

    def tearDown(self):
        os.chdir(self.orig_dir)
        shutil.rmtree(self.tmp_dir)

    def test_generate_index_grouping(self):
        generate_index('1.0')

        index_path = os.path.join(self.tmp_dir, 'locks', 'index.html')
        self.assertTrue(os.path.exists(index_path))

        with open(index_path) as f:
            content = f.read()

        # Version appears in title
        self.assertIn('for Version 1.0', content)

        # Split content by h2 sections for targeted assertions
        conda_section = content.split(
            '<h2>Conda Environments</h2>')[1].split('<h2>')[0]
        self.assertIn('heasoft', conda_section)
        self.assertIn('Julia', conda_section)

        pip_section = content.split(
            '<h2>pip Environments</h2>')[1].split('<h2>')[0]
        self.assertIn('core', pip_section)
        self.assertIn('fermi-gbm', pip_section)

        build_section = content.split(
            '<h2>Internal Build Versions</h2>')[1].split('<h2>')[0]
        self.assertIn('build-fornax-base', build_section)

        other_section = content.split('<h2>Other Dependencies</h2>')[1]
        self.assertIn('something-else.dat', other_section)


if __name__ == '__main__':
    unittest.main()
