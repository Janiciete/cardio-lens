"""Verify that the development environment can import each required dependency."""
from importlib import import_module, metadata
import platform
import sys

DEPENDENCIES = {
    "numpy": "numpy",
    "pandas": "pandas",
    "scipy": "scipy",
    "scikit-learn": "sklearn",
    "wfdb": "wfdb",
    "plotly": "plotly",
    "streamlit": "streamlit",
    "pytest": "pytest",
}


def main() -> int:
    print(f"Python: {sys.version.split()[0]}")
    print(f"Interpreter: {sys.executable}")
    print(f"Platform: {platform.platform()}")
    failures = []
    if sys.version_info[:2] not in ((3, 11), (3, 12)):
        print("NOTE: Python 3.11 or 3.12 is the recommended local environment.")
    for distribution, module in DEPENDENCIES.items():
        try:
            import_module(module)
            print(f"OK  {distribution}: {metadata.version(distribution)}")
        except Exception as exc:
            failures.append(distribution)
            print(f"FAIL {distribution}: {type(exc).__name__}: {exc}")
    if failures:
        print("Missing or broken dependencies:", ", ".join(failures))
        return 1
    print("CardioLens environment checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
