import os

try:
    from setuptools import setup, find_packages
except ImportError:
    from distutils.core import setup

    def find_packages(include=None):
        base_dir = os.path.dirname(__file__)
        packages = []
        include = list(include or [])

        for root, dirs, files in os.walk(base_dir):
            if "__init__.py" not in files:
                continue

            rel_path = os.path.relpath(root, base_dir)
            package_name = rel_path.replace(os.sep, ".") if rel_path != "." else ""

            for pattern in include:
                if pattern.endswith(".*"):
                    prefix = pattern[:-2]
                    if package_name == prefix or package_name.startswith(prefix + "."):
                        packages.append(package_name)
                        break
                elif package_name == pattern:
                    packages.append(package_name)
                    break

        return [pkg for pkg in packages if pkg]

setup(
    name="tellco-analytics",
    version="0.1.0",
    description="Reusable telecom xDR analytics: cleaning, feature engineering, engagement/experience/satisfaction clustering, and a lightweight feature store.",
    author="Dhiraj Sharma",
    packages=find_packages(include=["tellco_analytics", "tellco_analytics.*"]),
    python_requires=">=3.10",
    install_requires=[
        "pandas>=2.0",
        "numpy>=1.24",
        "scikit-learn>=1.3",
        "openpyxl>=3.1",
    ],
    extras_require={
        "dashboard": ["streamlit>=1.30", "plotly>=5.18"],
        "viz": ["matplotlib>=3.7", "seaborn>=0.13"],
        "tracking": ["mlflow>=2.10"],
        "dev": ["pytest>=7.4", "pytest-cov>=4.1"],
    },
)
