#!/usr/bin/env python3
"""
GitHub Analyzer 安装脚本
"""

from setuptools import setup, find_packages
import os

# 读取README文件
with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

# 读取requirements文件
with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="github-analyzer",
    version="1.0.0",
    author="GitHub Analyzer Team",
    author_email="contact@example.com",
    description="A powerful GitHub user and repository analysis tool",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/example/github-analyzer",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.7",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "github-analyzer=github_analyzer:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    keywords="github analysis repository scoring ranking",
    project_urls={
        "Bug Reports": "https://github.com/example/github-analyzer/issues",
        "Source": "https://github.com/example/github-analyzer",
        "Documentation": "https://github.com/example/github-analyzer#readme",
    },
)