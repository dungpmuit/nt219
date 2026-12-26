#!/usr/bin/env python3
"""Chạy lại make_manifest.py từ ASCAD.h5 và đối chiếu với manifest đã bàn giao (T12.2).

Dùng (từ thư mục gốc repo):  python src/data/check_manifest_regen.py <đường dẫn ASCAD.h5>
Ghi log: experiments/logs/t12.2-regen.json. Mã thoát 0 khi đạt, 1 khi lệch.
"""
import csv, datetime, hashlib, json, os, platform, subprocess, sys, tempfile
from pathlib import Path

import h5py
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "src/data/make_manifest.py"
MANIFEST = ROOT / "data/manifests/manifest.csv"
LOG = ROOT / "experiments/logs/t12.2-regen.json"

EXPECTED = {
    "ascad_h5": "f56625977fb6db8075ab620b1f3ef49a2a349ae75511097505855376e9684f91",
    "make_manifest_py": "e33041b4a6d48e6b90ed8313a4f7b98acd66b3f589db4d6cca1fc37adadba0eb",
    "manifest_delivered": "6da2e0ee7269fe9122c2156fa922eca009b696293f5393615de2b7e0d4adcd76",
    "manifest_regenerated": "6da2e0ee7269fe9122c2156fa922eca009b696293f5393615de2b7e0d4adcd76",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_blob(path):
    # Trùng với `git hash-object` khi tệp không bị đổi xuống dòng (.gitattributes: -text)
    data = path.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main(h5_path):
    started = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    with tempfile.TemporaryDirectory() as out:
        run = subprocess.run(
            [sys.executable, str(SCRIPT), str(h5_path), out],
            env={**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"},
            capture_output=True, encoding="utf-8",
        )
        if run.returncode != 0:
            print(run.stderr)
            return 1
        with open(Path(out) / "summary_counts.csv", newline="", encoding="utf-8") as f:
            counts = list(csv.DictReader(f))
        actual = {
            "ascad_h5": sha256(h5_path),
            "make_manifest_py": sha256(SCRIPT),
            "manifest_delivered": sha256(MANIFEST),
            "manifest_regenerated": sha256(Path(out) / "manifest.csv"),
        }
    checks = {k: {"expected": EXPECTED[k], "actual": actual[k], "match": actual[k] == EXPECTED[k]}
              for k in EXPECTED}
    ok = all(c["match"] for c in checks.values())
    log = {
        "task": "T12.2",
        "result": "PASS" if ok else "FAIL",
        "started_at": started,
        "command": "python src/data/make_manifest.py ASCAD.h5 <thư mục tạm>",
        "sha256": checks,
        "make_manifest_git_blob": git_blob(SCRIPT),
        "counts": counts,
        "stdout": run.stdout.splitlines(),
        "environment": {"python": platform.python_version(), "numpy": np.__version__,
                        "h5py": h5py.__version__, "platform": platform.platform()},
    }
    LOG.parent.mkdir(parents=True, exist_ok=True)
    LOG.write_bytes((json.dumps(log, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    for k, c in checks.items():
        print("OK  " if c["match"] else "LECH", k, c["actual"])
    print("KET QUA:", log["result"])
    print("Log:", LOG)
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(Path(sys.argv[1]).resolve()))
