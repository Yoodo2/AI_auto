#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI辅助UI自动化Page对象生成工具 - 项目安装配置
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="ai-page-generator",
    version="1.0.0",
    author="AI Automation Team",
    author_email="team@example.com",
    description="AI辅助UI自动化Page对象生成工具 - 自动生成移动端UI测试代码",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-org/ai-page-generator",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.10",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "generate-page=generate_page:main",
            "ai-page-gen=generate_page:main",
        ],
    },
    include_package_data=True,
    package_data={
        "src": ["*.yaml"],
    },
    keywords="ui-automation, page-object, ai, mobile-testing, android, ios",
    project_urls={
        "Documentation": "https://github.com/your-org/ai-page-generator/docs",
        "Source": "https://github.com/your-org/ai-page-generator",
        "Tracker": "https://github.com/your-org/ai-page-generator/issues",
    },
)