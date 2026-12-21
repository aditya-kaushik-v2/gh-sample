"""Run all Great Expectations DataFrame examples in order.

Run:
    conda run -n py312 python examples/run_all.py
"""

import subprocess
import sys
from pathlib import Path

EXAMPLES_DIR = Path(__file__).parent


def main() -> int:
    scripts = sorted(EXAMPLES_DIR.glob("[0-9][0-9]_*.py"))
    failed = []
    for script in scripts:
        proc = subprocess.run([sys.executable, str(script)], check=False)
        if proc.returncode != 0:
            failed.append(script.name)
        print()

    print(f"Ran {len(scripts)} examples: {len(scripts) - len(failed)} succeeded, {len(failed)} failed")
    if failed:
        print("Failed:", ", ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
