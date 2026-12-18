"""Download public CPU inference binaries and pinned GGUF model weights."""

import hashlib
import json
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNTIME = ROOT / "tools/e1-runtime"
ASSETS = [
    {"name": "llama-cpu.zip", "url": "https://github.com/ggml-org/llama.cpp/releases/download/b13368/llama-b13368-bin-win-cpu-x64.zip",
     "expected_sha256": "6ddc1b22f4d41c191097cb1474e6ccc64d76f006c2b178cb04c61e64cddc103f", "kind": "runtime", "version": "b13368"},
    {"name": "qwen.gguf", "url": "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/9217f5db79a29953eb74d5343926648285ec7e67/qwen2.5-0.5b-instruct-q4_k_m.gguf",
     "expected_sha256": "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db",
     "kind": "model", "family": "F1", "model": "Qwen2.5-0.5B-Instruct", "source_url": "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF", "license": "Apache-2.0"},
    {"name": "llama.gguf", "url": "https://huggingface.co/bartowski/Llama-3.2-1B-Instruct-GGUF/resolve/067b946cf014b7c697f3654f621d577a3e3afd1c/Llama-3.2-1B-Instruct-Q4_K_M.gguf",
     "expected_sha256": "6f85a640a97cf2bf5b8e764087b1e83da0fdb51d7c9fab7d0fece9385611df83",
     "kind": "model", "family": "F2", "model": "Llama-3.2-1B-Instruct", "source_url": "https://huggingface.co/bartowski/Llama-3.2-1B-Instruct-GGUF", "license": "Llama 3.2 Community License"},
]


def download(asset: dict) -> dict:
    path = RUNTIME / asset["name"]
    if not path.exists():
        request = urllib.request.Request(asset["url"], headers={"User-Agent": "e1-local-controlled-pilot/1.0"})
        with urllib.request.urlopen(request, timeout=120) as response, path.open("xb") as output:
            total = 0
            last = 0
            while chunk := response.read(1024 * 1024):
                output.write(chunk)
                total += len(chunk)
                if total - last >= 64 * 1024 * 1024:
                    print(asset["name"], total, "bytes", flush=True)
                    last = total
    with path.open("rb") as handle:
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    if asset.get("expected_sha256") and digest != asset["expected_sha256"]:
        raise ValueError("Published runtime digest mismatch")
    if asset["kind"] == "model":
        with path.open("rb") as handle:
            if handle.read(4) != b"GGUF":
                raise ValueError("Expected GGUF model weights")
    print(asset["name"], "verified", path.stat().st_size, flush=True)
    return {**asset, "sha256": digest, "bytes": path.stat().st_size}


def main() -> None:
    RUNTIME.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        assets = list(pool.map(download, ASSETS))
    with zipfile.ZipFile(RUNTIME / "llama-cpu.zip") as archive:
        for name in archive.namelist():
            target = (RUNTIME / "bin" / name).resolve()
            if not target.is_relative_to((RUNTIME / "bin").resolve()):
                raise ValueError("Unexpected archive path")
        archive.extractall(RUNTIME / "bin")
    manifest = {"api_spend": 0, "inference": "local CPU only", "assets": assets}
    (Path(__file__).parent / "dependencies.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
