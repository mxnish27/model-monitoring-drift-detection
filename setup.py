from setuptools import setup, find_packages

setup(
    name="fraud-detection-monitoring",
    version="1.0.0",
    description="Fraud Detection with Model Monitoring and Drift Detection",
    author="Your Name",
    author_email="your.email@example.com",
    packages=find_packages(),
    install_requires=[
        "fastapi==0.104.1",
        "uvicorn==0.24.0",
        "pydantic==2.5.0",
        "xgboost==2.0.3",
        "scikit-learn==1.3.2",
        "pandas==2.1.3",
        "numpy==1.26.2",
        "evidently==0.4.11",
        "prometheus-client==0.19.0",
        "python-multipart==0.0.6",
        "joblib==1.3.2",
        "matplotlib==3.8.2",
        "seaborn==0.13.0",
        "python-dotenv==1.0.0",
        "requests==2.31.0",
    ],
    python_requires=">=3.10",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Programming Language :: Python :: 3.10",
    ],
)
