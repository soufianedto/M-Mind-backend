from setuptools import setup, find_packages

setup(
    name="Backend",
    version="0.1.0",
    description="FastAPI sentiment analysis service",
    packages=find_packages(where='.'),
    include_package_data=True,
    install_requires=[
        "fastapi>=0.95",
        "uvicorn[standard]>=0.21",
        "pydantic>=1.10",
        "transformers>=4.0",
        "torch>=2.0",
    ],
    python_requires='>=3.9',
)
