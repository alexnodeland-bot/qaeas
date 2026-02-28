#!/usr/bin/env python
"""Setup script for QAEAS package."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="qaeas",
    version="0.1.0",
    author="Alex Nodeland",
    author_email="alex@ournature.studio",
    description="Quantum-Assisted Evolutionary Audio Synthesis",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/alexnodeland/qaeas",
    project_urls={
        "Bug Tracker": "https://github.com/alexnodeland/qaeas/issues",
        "Documentation": "https://alexnodeland.github.io/qaeas/",
        "Source Code": "https://github.com/alexnodeland/qaeas",
    },
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Multimedia :: Sound/Audio",
        "Topic :: Scientific/Engineering",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.9",
    install_requires=[
        "numpy>=1.20",
    ],
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.12",
            "black>=21.0",
            "flake8>=3.9",
            "mypy>=0.900",
        ],
        "quantum": [
            "qiskit>=0.39",
            "qiskit-ibm-runtime>=0.9",
        ],
    },
    entry_points={
        "console_scripts": [
            "qaeas=qaeas.cli:main",
        ],
    },
    keywords=[
        "quantum",
        "computing",
        "audio",
        "synthesis",
        "genetic algorithm",
        "machine learning",
        "QAOA",
        "NISQ",
    ],
)
