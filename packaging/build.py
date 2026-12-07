"""Build the npm and PyPI packages from ../data/*.jsonl.

Usage: python3 packaging/build.py
Output: packaging/dist/ (npm tarball, wheel and sdist), git-ignored.
"""
import json, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DIST = HERE / "dist"
CONFIG = json.loads((HERE / "config.json").read_text())


def jsonl(name):
    with open(ROOT / "data" / f"{name}.jsonl", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def main():
    shutil.rmtree(DIST, ignore_errors=True)
    out = DIST / "out"
    out.mkdir(parents=True)

    # npm: package sources + data as JSON arrays
    npm = DIST / "npm"
    shutil.copytree(HERE / "npm", npm)
    shutil.copy(ROOT / "LICENSE", npm / "LICENSE")
    (npm / "data").mkdir()
    for name in CONFIG["tables"]:
        (npm / "data" / f"{name}.json").write_text(
            json.dumps(jsonl(name), ensure_ascii=False), encoding="utf-8")
    subprocess.run(["npm", "pack", "--pack-destination", str(out)], cwd=npm, check=True)

    # Python: package sources + data as JSONL inside the package
    py = DIST / "python"
    shutil.copytree(HERE / "python", py)
    shutil.copy(ROOT / "LICENSE", py / "LICENSE")
    pkg_data = py / "src" / CONFIG["python_package"] / "data"
    pkg_data.mkdir()
    for name in CONFIG["tables"]:
        shutil.copy(ROOT / "data" / f"{name}.jsonl", pkg_data / f"{name}.jsonl")
    code = ("import sys; from setuptools import build_meta as b; "
            "d = sys.argv[1]; print(b.build_wheel(d)); print(b.build_sdist(d))")
    subprocess.run([sys.executable, "-c", code, str(out)], cwd=py, check=True)

    for f in sorted(out.iterdir()):
        print(f"{f.stat().st_size // 1024:>6} KB  {f.name}")


if __name__ == "__main__":
    main()
