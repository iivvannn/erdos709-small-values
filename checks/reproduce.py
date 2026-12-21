"""Recompute the proof in a temporary directory, then run all controls."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PYTHON = [sys.executable, "-B"]


def run(cmd, output=None):
    if output is None:
        subprocess.run(cmd, check=True, cwd=ROOT)
    else:
        with output.open("wb") as stream:
            subprocess.run(cmd, check=True, cwd=ROOT, stdout=stream)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpp", action="store_true",
                        help="also compile and run the C++17 implementation")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as d:
        path = Path(d)
        pylog = path / "python.txt"
        print("Recomputing with Python...", flush=True)
        run(PYTHON + ["checks/verify.py"], pylog)
        for name in ("python", "cpp"):
            saved = ROOT / "results" / (name + ".txt")
            # Ignore row order but retain multiplicities.
            if sorted(pylog.read_text().splitlines()) != sorted(saved.read_text().splitlines()):
                raise ValueError(f"disagreement with {saved}")
        cpp = ROOT / "results/cpp.txt"
        if args.cpp:
            exe = path / ("checker.exe" if os.name == "nt" else "checker")
            print("Recomputing with C++...", flush=True)
            run([os.getenv("CXX", "g++"), "-std=c++17", "-O3",
                 "checks/crosscheck.cpp", "-o", str(exe)])
            cpp = path / "cpp.txt"
            run([str(exe)], cpp)
        else:
            print("Using the archived C++ run. Use --cpp to rerun it.", flush=True)
        run(PYTHON + ["checks/audit.py", str(pylog), str(cpp)])


if __name__ == "__main__":
    main()
