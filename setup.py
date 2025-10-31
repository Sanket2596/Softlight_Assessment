"""
Setup script for the browser automation system.
"""
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="browser-automation-system",
    version="0.1.0",
    author="Your Name",
    description="Browser automation system with AI integration",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "playwright>=1.48.0",
        "Pillow>=11.0.0",
        "pydantic>=2.9.2",
        "python-dotenv>=1.0.1",
        "structlog>=24.4.0",
        "aiohttp>=3.11.2",
    ],
    extras_require={
        "dev": [
            "pytest>=8.3.3",
            "pytest-asyncio>=0.24.0",
            "pytest-playwright>=0.5.2",
        ],
        "ai": [
            "openai>=1.54.3",
            "anthropic>=0.39.0",
        ],
    },
)

