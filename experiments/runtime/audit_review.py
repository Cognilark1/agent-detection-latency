"""Conservative paired-median sensitivity and current binary provenance."""

import hashlib
import json
import math
import subprocess
from statistics import median

from experiments.runtime.benchmark import DIRECTORY, ROOT
from experiments.runtime.independent import bootstrap


def median_interval(values: list[float]) -> dict:
    n = len(values)
    eligible = [k for k in range(1, n // 2 + 1)
                if 1 - 2 * sum(math.comb(n, i) for i in range(k)) / 2 ** n >= .95]
    if not eligible:
        return {"n": n, "lower": None, "upper": None, "scope": "No finite order-statistic interval reaches 95% coverage."}
    k = max(eligible)
    ordered = sorted(values)
    return {"n": n, "rank": k, "lower": ordered[k - 1], "upper": ordered[n - k],
            "coverage_under_iid_continuous": 1 - 2 * sum(math.comb(n, i) for i in range(k)) / 2 ** n,
            "scope": "Conservative sign/order-statistic interval under independent continuous paired differences; not a guarantee under serial dependence."}


def main() -> None:
    folder = DIRECTORY / "audit"
    result = json.loads((folder / "repeated/summary.json").read_text(encoding="utf-8"))
    tools = json.loads((folder / "repeated/tools.json").read_text(encoding="utf-8"))
    profiles = json.loads((folder / "repeated/profiles.json").read_text(encoding="utf-8"))
    sensitivity: dict = {}
    for name, rows, field in (("tools", tools, "parallel"), ("profile", profiles, "profiled")):
        deltas = result[name]["raw_deltas_ms"]
        groups = {}
        for first in (False, True):
            values = [deltas[i] for i in range(len(deltas)) if any(r["pair"] == i and r["position"] == 0 and r[field] is first for r in rows)]
            groups[str(first)] = {"n": len(values), "median_true_minus_false_ms": median(values)}
        sensitivity[name] = {"order_strata": groups, "conservative_median_interval": median_interval(deltas),
                             "block_sensitivity": [bootstrap(deltas, block) for block in (1, 2, 5, 10)]}
    sensitivity["interpretation"] = "Tool contrast is confined to the randomized read-only fixture. Profile differences include large negative and positive pairs; its conservative interval includes zero. At n=10, a circular block of length 10 merely rotates the same sample and produces a degenerate interval. Block sensitivity is not a precision guarantee."
    (folder / "contrast_sensitivity.json").write_text(json.dumps(sensitivity, indent=2) + "\n", encoding="utf-8")
    binary = ROOT / "tools/e1-runtime/bin/llama-server.exe"
    libraries = {}
    version: dict = {"status": "NOT_AVAILABLE"}
    if binary.is_file():
        libraries = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(binary.parent.glob("*.dll"))}
        try:
            process = subprocess.run([str(binary), "--version"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     timeout=5, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            version = {"exit_code": process.returncode, "output": process.stdout.decode("utf-8", errors="replace")}
        except (OSError, subprocess.TimeoutExpired) as error:
            version = {"status": type(error).__name__}
    manifest = {"packaged_libraries_at_audit": libraries, "version_at_audit": version,
                "scope": "Current package provenance only. The original smoke report pinned the launcher but omitted DLL hashes; this audit cannot attest their historical state. Future smoke runs capture packaged library hashes."}
    (folder / "software_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"tool_interval": sensitivity["tools"]["conservative_median_interval"],
                      "profile_interval": sensitivity["profile"]["conservative_median_interval"],
                      "interpretation": sensitivity["interpretation"], "manifest_scope": manifest["scope"], "current_version": version}, indent=2))


if __name__ == "__main__":
    main()
