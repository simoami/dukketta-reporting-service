#!/usr/bin/env python3.7

from distutils.core import setup
from setuptools.command.test import test as TestCommand

import os.path
import sys

import sys
PY36 = sys.version_info[:2] >= (3, 6)

print('>>>', PY36, sys.version_info)

root_dir = os.path.dirname(os.path.abspath(__file__))
# version = open(os.path.join(root_dir, 'VERSION')).read()
long_description = open(os.path.join(root_dir, 'README.md')).read()

install_requires = [
    'connexion[aiohttp]>=2',
    'connexion[swagger-ui]',
    'aiohttp>=3.5.4',
    'uvloop>=0.12.1',
    'python-json-logger',
    'typing-inspect>=0.4.0',
    'gunicorn',
    'pathlib2'
]

tests_require = [
    'pytest',
    'pathlib2'
    # 'pytest-cov',
    # 'pytest-asyncio',
    # 'asynctest',
    # 'pathlib2'
]

setup_requires = [
    'pytest-runner'
]


class PyTest(TestCommand):

    user_options = [
        ('cov-html=', None, 'Generate html report'),
        ('filter=', None, "Pytest setence to filter (see pytest '-k' option)")
    ]

    def initialize_options(self):
        TestCommand.initialize_options(self)
        # self.pytest_args = ['--cov', 'src', '-xvv']
        self.pytest_args = ['-xvv']
        self.cov_html = False
        self.filter = False

    def finalize_options(self):
        TestCommand.finalize_options(self)

        if self.cov_html:
            self.pytest_args.extend(['--cov-report', 'html'])
        # else:
        #     self.pytest_args.extend(['--cov-report', 'term-missing'])

        if self.filter:
            self.pytest_args.extend(['-k', self.filter])

        self.pytest_args.extend(['tests'])

    def run_tests(self):
        import pytest

        errno = pytest.main(self.pytest_args)
        sys.exit(errno)


setup(
    name='reporting-service',
    version='1.0',
    packages=['src.models'],
    url='https://bitbucket.org/simo_dukketta/reporting-service',
    license='',
    author='Simo Moujami',
    author_email='smoujami@dukketta.com',
    description=long_description,
    # setup_requires=setup_requires,
    install_requires=install_requires,
    tests_require=tests_require,
    cmdclass={'test': PyTest},
    test_suite='tests'
)
