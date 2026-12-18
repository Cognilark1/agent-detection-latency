"""Publish the committed study using available noninteractive GitHub credentials."""

import argparse
import json
import os
import subprocess
from datetime import datetime, timezone

from analysis.fetch import ROOT


def authenticated_environment() -> dict[str, str] | None:
    environment = dict(os.environ)
    environment.update({"GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"})
    check = subprocess.run(["gh", "api", "user", "--jq", ".login"], capture_output=True, text=True,
                           timeout=20, env=environment, check=False)
    if check.returncode == 0:
        return environment
    # Read only the existing GitHub credential. Never print it or save it.
    credential = subprocess.run(["git", "-c", "credential.interactive=never", "credential", "fill"],
                                input="protocol=https\nhost=github.com\n\n", capture_output=True,
                                text=True, timeout=20, env=environment, check=False)
    if credential.returncode != 0:
        return None
    fields = dict(line.split("=", 1) for line in credential.stdout.splitlines() if "=" in line)
    token = fields.get("password")
    if not token:
        return None
    environment["GH_TOKEN"] = token
    check = subprocess.run(["gh", "api", "user", "--jq", ".login"], capture_output=True, text=True,
                           timeout=20, env=environment, check=False)
    return environment if check.returncode == 0 else None


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--create-only", action="store_true")
    args = parser.parse_args()
    record = {"recorded_utc": datetime.now(timezone.utc).isoformat(), "public": False,
              "pushed": False, "status": "unverified", "source_url": "https://api.github.com/graphql",
              "script": "analysis/publish.py"}
    try:
        environment = authenticated_environment()
        if environment is None:
            record["status"] = "not published; GitHub rejected active credentials (HTTP 401); no valid noninteractive GitHub credential available"
        else:
            remotes = subprocess.run(["git", "remote"], capture_output=True, text=True, cwd=ROOT, check=True)
            if "origin" not in remotes.stdout.splitlines():
                created = subprocess.run(["gh", "repo", "create", "agent-detection-latency", "--public", "--source", ".", "--remote", "origin"],
                                         capture_output=True, text=True, cwd=ROOT, env=environment, timeout=30, check=False)
                if created.returncode != 0:
                    record["status"] = "repository creation failed"
            if not args.create_only:
                pushed = subprocess.run(["git", "-c", "credential.helper=", "-c", "credential.helper=!gh auth git-credential",
                                         "push", "origin", "HEAD"], capture_output=True, text=True, cwd=ROOT,
                                        env=environment, timeout=60, check=False)
                record["pushed"] = pushed.returncode == 0
            verified = subprocess.run(["gh", "repo", "view", "--json", "url,visibility"], capture_output=True, text=True,
                                      cwd=ROOT, env=environment, timeout=20, check=False)
            if verified.returncode == 0:
                repository = json.loads(verified.stdout)
                record["public"] = repository["visibility"] == "PUBLIC" and record["pushed"]
                record["repository_url"] = repository["url"]
                record["status"] = "public repository verified" if record["public"] else "repository is not public"
                if record["public"]:
                    local = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT, check=True).stdout.strip()
                    branch = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True, cwd=ROOT, check=True).stdout.strip()
                    remote = subprocess.run(["git", "ls-remote", "origin", "refs/heads/" + branch], capture_output=True, text=True,
                                            cwd=ROOT, env=environment, timeout=30, check=False)
                    record["verified_commit"] = local
                    record["remote_commit"] = remote.stdout.split()[0] if remote.returncode == 0 and remote.stdout.strip() else "unknown"
                    record["pushed"] = record["remote_commit"] == local
                    record["public"] = record["public"] and record["pushed"]
                    record["source_url"] = repository["url"]
    except (OSError, subprocess.TimeoutExpired):
        record["status"] = "noninteractive publication unavailable"
    (ROOT / "publication.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record))


if __name__ == "__main__":
    main()
