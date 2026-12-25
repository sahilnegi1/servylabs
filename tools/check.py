"""Run from any directory. Exit at the first failing check."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    print("+", *args, flush=True)
    subprocess.run(args, cwd=ROOT, check=True)


if __name__ == "__main__":
    for path in [*sorted((ROOT / "dist").glob("*.js")), ROOT / "tests/browser.js"]:
        run("node", "--check", str(path.relative_to(ROOT)))
    run("node", "--test", "tests/logic.test.js")
    run(sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v")
    run(sys.executable, "tests/browser_checks.py")
