"""
Setup configuration for the Research and Knowledge Distillation System
"""

from setuptools import setup, find_packages
import os

# Read the contents of the README file
this_directory = os.path.abspath(os.path.dirname(__file__))
with open(os.path.join(this_directory, 'README.md'), encoding='utf-8') as f:
    long_description = f.read()

# Read the requirements from requirements.txt
with open(os.path.join(this_directory, 'requirements.txt'), encoding='utf-8') as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

setup(
    name='research-knowledge-distillation-system',
    version='1.0.0',
    author='Research and Knowledge Distillation System',
    author_email='contact@example.com',
    description='A system for progressive discovery and wisdom distillation based on the axiom "Everything is Information, Memory, and Graph"',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/your-username/research-knowledge-distillation-system',
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Science/Research',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
    ],
    python_requires='>=3.8',
    install_requires=requirements,
    entry_points={
        'console_scripts': [
            'rkds=src.main:main',  # Command line interface
        ],
    },
    keywords='research, knowledge, distillation, ai, graph, discovery',
    project_urls={
        'Documentation': 'https://github.com/your-username/research-knowledge-distillation-system#readme',
        'Source': 'https://github.com/your-username/research-knowledge-distillation-system',
        'Tracker': 'https://github.com/your-username/research-knowledge-distillation-system/issues',
    },
)