#!/usr/bin/env python3
"""Audit manifest, split hashes, license metadata and raw-data exclusion for T41.2."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from src.runlog import now, write_json


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()


def main(root):
    root = Path(root)
    meta = json.loads((root / "data/manifests/dataset_manifest.json").read_text(encoding="utf-8"))
    files = {
        "manifest.csv": root / "data/manifests/manifest.csv",
        "split_s-v0.csv": root / "data/manifests/split_s-v0.csv",
        "split_s-v0_dev.csv": root / "data/manifests/split_s-v0_dev.csv",
        "dataset_manifest.json": root / "data/manifests/dataset_manifest.json",
        "source_record": root / "data/manifests/t11.1-ascad-source.md",
    }
    hashes = {name: {"exists": p.exists(), "bytes": p.stat().st_size if p.exists() else None,
                    "sha256": sha(p) if p.exists() else None} for name, p in files.items()}
    raw_tracked = subprocess.check_output(["git", "ls-files", "data/raw"], cwd=root, text=True).splitlines()
    raw_tracked = [x for x in raw_tracked if x != "data/raw/.gitkeep"]
    ascad = root / "data/raw/ASCAD.h5"
    local_ascad = {"exists": ascad.exists(), "bytes": ascad.stat().st_size if ascad.exists() else None,
                   "sha256": sha(ascad) if ascad.exists() else None}
    expected = {"manifest.csv": meta["trace_manifest"]["sha256"],
                "split_s-v0_dev.csv": "ac752d70954dca1f4578ae615e397618f6b8a9d9bf9ab5556aceabb72c92e1ff"}
    checks = {
        "manifest_hash_matches_metadata": hashes["manifest.csv"]["sha256"] == expected["manifest.csv"],
        "dev_split_hash_matches_config": hashes["split_s-v0_dev.csv"]["sha256"] == expected["split_s-v0_dev.csv"],
        "raw_trace_not_tracked": raw_tracked == [],
        "license_present": bool(meta["source"].get("license_dataset_portal") and meta["source"].get("license_upstream_repository")),
        "local_ascad_hash_matches_metadata": local_ascad["sha256"] == next((x["sha256"] for x in meta["files"] if x["name"] == "ASCAD.h5"), None),
    }
    out = root / "experiments/logs/t41.2_manifest_audit.json"
    write_json(out, {"task": "T41.2", "started_at": now(), "finished_at": now(),
                     "final_test_read": False, "hashes": hashes, "local_ascad": local_ascad,
                     "raw_tracked": raw_tracked, "checks": checks,
                     "source": meta["source"], "trace_manifest": meta["trace_manifest"]})
    print(json.dumps({"output": str(out), "checks": checks}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
