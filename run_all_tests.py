#!/usr/bin/env python3
"""Run the complete 256-test unit suite and 18 Jupyter notebooks for the handbook."""
import subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
print("1. Running full unit test suite (256 tests)...")
r1 = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "lab"), "-v"], check=True)
print("\n2. Executing all 18 companion Jupyter notebooks...")
r2 = subprocess.run([sys.executable, "run_notebooks.py"], cwd=str(ROOT / "lab"), check=True)
print("\nALL 256 UNIT TESTS AND 18 JUPYTER NOTEBOOKS PASSED!")
