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
    parser.add_argument("--full-chain", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    output = root / "docs/history/phases" / (args.phase + "_checks.txt")
    output.parent.mkdir(parents=True, exist_ok=True)
    commands = [[sys.executable, "-m", "ruff", "check", "."],
                [sys.executable, "-m", "mypy", *args.modules],
                [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
                [sys.executable, "-m", "unittest", "test_offline", "-v"]]
    expected = [0] * len(commands)
    if args.full_chain:
        commands += [[sys.executable, "protocol_gate.py", "--output", "protocol_acceptance.json"],
                     [sys.executable, "-m", "analysis.run"],
                     [sys.executable, "protocol_gate.py", "--require-research-pass"],
                     [sys.executable, "-m", "analysis.release_check"],
                     [sys.executable, "-m", "analysis.final_verification"]]
        expected += [0, 0, 1, 0, 0]
    os.environ["PYTHONIOENCODING"] = "utf-8"
    with output.open("a", encoding="utf-8", newline="\n") as log:
        for command, expected_code in zip(commands, expected, strict=True):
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
            if result.returncode != expected_code:
                raise SystemExit(result.returncode or 1)


if __name__ == "__main__":
    main()
