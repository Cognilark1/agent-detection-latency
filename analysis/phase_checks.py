"""Run required phase checks and retain their exact combined terminal output."""

import argparse
import os
import subprocess
import sys
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase")
    parser.add_argument("modules", nargs="+")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    output = root / "history/phases" / (args.phase + "_checks.txt")
    output.parent.mkdir(parents=True, exist_ok=True)
    commands = [[sys.executable, "-m", "ruff", "check", "."],
                [sys.executable, "-m", "mypy", *args.modules],
                [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
                [sys.executable, "-m", "unittest", "test_offline", "-v"]]
    os.environ["PYTHONIOENCODING"] = "utf-8"
    with output.open("a", encoding="utf-8", newline="\n") as log:
        for command in commands:
            header = subprocess.list2cmdline(command) + "\n"
            print(header, end="", flush=True)
            log.write(header)
            result = subprocess.run(command, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            text = result.stdout.decode("utf-8")
            print(text, end="", flush=True)
            log.write(text)
            footer = f"exit_code={result.returncode}\n"
            print(footer, end="", flush=True)
            log.write(footer)
            log.flush()
            if result.returncode:
                raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
