from setuptools import setup

setup(
    name="axiomara-client",
    version="0.1.0",
    description="Python client library for the Axiomara API",
    packages=["axiomara_client"],
    install_requires=[
        "requests>=2.32.5",
        "pydantic>=2.12.5",
    ],
    package_dir={"axiomara_client": "axiomara_client"},
    python_requires=">=3.8",
)
