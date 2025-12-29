from setuptools import setup

setup(
    name="deepalpharesearch-client",
    version="0.1.0",
    description="Python client library for the DeepAlphaResearch API",
    packages=["deepalpharesearch_client"],
    install_requires=[
        "requests>=2.32.5",
        "pydantic>=2.12.5",
    ],
    package_dir={"deepalpharesearch_client": "."},
    python_requires=">=3.8",
)
