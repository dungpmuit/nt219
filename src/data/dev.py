"""Đọc tập development (train và val). Không mở nhóm Attack_traces, nên không chạm final test."""
import csv
import hashlib
import json
from pathlib import Path

import h5py
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
N_DEV = 50_000


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_config(path):
    path = Path(path)
    return json.loads(path.read_text(encoding="utf-8")), sha256(path)


def check_inputs(cfg):
    """Dừng nếu một tệp đầu vào không đúng SHA-256 đã khóa trong config."""
    for key in ("dataset", "manifest", "dev_ids"):
        actual = sha256(ROOT / cfg[key])
        if actual != cfg[key + "_sha256"]:
            raise SystemExit(f"{cfg[key]} sai SHA-256: {actual}")


def load_dev(cfg):
    """Trả về dict: index, trace_id, split, g1, g2 (theo thứ tự chỉ số) và X int8 (50000, 700)."""
    with open(ROOT / cfg["dev_ids"], newline="", encoding="utf-8") as f:
        ids = {r["trace_id"]: r["split"] for r in csv.DictReader(f)}
    index, tid, split, g1, g2 = [], [], [], [], []
    with open(ROOT / cfg["manifest"], newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["trace_id"] not in ids:
                continue
            if r["split"] != ids[r["trace_id"]] or r["qc_flag"] != "ok":
                raise SystemExit(f"{r['trace_id']}: split hoặc qc_flag không khớp")
            index.append(int(r["raw_index"]))
            tid.append(r["trace_id"])
            split.append(r["split"])
            g1.append(int(r["group_g1"]))
            g2.append(int(r["group_g2"]))
    index = np.array(index)
    if len(index) != N_DEV or index.max() >= N_DEV or (np.diff(index) != 1).any():
        raise SystemExit("Danh sách development không đúng 0..49999")
    with h5py.File(ROOT / cfg["dataset"], "r") as f:
        X = f["Profiling_traces/traces"][:]
    return {"index": index, "trace_id": np.array(tid), "split": np.array(split),
            "g1": np.array(g1), "g2": np.array(g2), "X": X}
