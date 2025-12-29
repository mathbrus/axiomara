from setuptools import setup, find_packages

setup(
    name="deepalpharesearch-client",
    version="0.1.0",
    description="Python client library for the DeepAlphaResearch API",
    packages=find_packages(),
    install_requires=[
        "requests>=2.32.5",
        "pydantic>=2.12.5",
    ],
    python_requires=">=3.8",
)
