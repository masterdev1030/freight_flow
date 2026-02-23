from setuptools import setup, find_packages

setup(
    name="freight_flow",
    version="0.4.1",
    packages=find_packages(),
    install_requires=[
        "pyyaml>=6.0",
        "rich>=13.0",
    ],
    entry_points={
        "console_scripts": [
            "freightflow=cli.app:main",
        ],
    },
    python_requires=">=3.10",
)
