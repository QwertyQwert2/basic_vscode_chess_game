#!/usr/bin/env python3
"""Setup configuration for Two-Player Chess."""

from setuptools import setup, find_packages

setup(
    name='twoplayer-chess',
    version='1.0.0',
    author='Chess Dev',
    author_email='dev@chess.local',
    description='A two-player chess application with board flipping',
    long_description='A desktop chess game for two local players with automatic board flipping after each move',
    long_description_content_type='text/plain',
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    python_requires='>=3.6',
    install_requires=[
        'PyQt5>=5.15.0',
    ],
    entry_points={
        'console_scripts': [
            'twoplayer-chess=__main__:main',
        ],
    },
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: End Users/Desktop',
        'Topic :: Games/Entertainment :: Board Games',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.6',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
    ],
)
