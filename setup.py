#!/usr/bin/env python3.7

from distutils.core import setup
from setuptools.command.test import test as TestCommand

import sys
import os.path

#root_dir = os.path.dirname(os.path.abspath(__file__))
# version = open(os.path.join(root_dir, 'VERSION')).read()
#long_description = open(os.path.join(root_dir, 'README.md')).read()

install_requires = [
    'aiohttp>=3.5.4',
    'uvloop>=0.12.1',
    # 'connexion[aiohttp]==0.2.6',
    'connexion==2.2.0',
    'connexion-aiohttp==1.5',
    'python-json-logger>=0.1.10',
    'typing-inspect>=0.4.0'
    # 'gunicorn'
]

tests_require = [
    'pytest',
    # 'pytest-cov',
    # 'pytest-asyncio',
    # 'asynctest'
]

# setup_requires = [
#     'pytest-runner'
# ]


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
    description='',
    # setup_requires=setup_requires,
    install_requires=install_requires,
    tests_require=tests_require,
    cmdclass={'test': PyTest},
    test_suite='tests'
)
