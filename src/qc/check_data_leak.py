#!/usr/bin/env python3
"""T20.2 · Kiem tra ro du lieu giua cac tap.

Kiem tra:
  1. Khong co trace_id trung nhau giua train va val.
  2. So trace co byte giong het nhau giua train va val.
  3. So plaintext[2] lap va so plaintext day du (16 byte) trung giua train va val.
  4. Xac nhan dau vao mo hinh (tu pipeline mac_dinh) khong bao gom plaintext/khoa/mask/nhan.

Dung:
    python -m src.qc.check_data_leak configs/e1.json experiments/logs/t20.2-data-leak.json
"""
import hashlib
import json
import sys
from pathlib import Path

import h5py
import numpy as np

from src.data.dev import check_inputs, load_config, load_dev
from src.runlog import env, now, write_json

ROOT = Path(__file__).resolve().parents[2]


def run(cfg_path, out_path):
    started = now()
    cfg, cfg_sha = load_config(cfg_path)
    check_inputs(cfg)
    d = load_dev(cfg)

    split = d["split"]
    tid = d["trace_id"]

    # 1. Trung ID giua train va val
    id_train = set(tid[split == "train"])
    id_val   = set(tid[split == "val"])
    id_chung = id_train & id_val
    print(f"ID trung train-val: {len(id_chung)}")

    # 2. Plaintext va trace tu h5
    train_idx = np.where(split == "train")[0]
    val_idx   = np.where(split == "val")[0]

    with h5py.File(ROOT / cfg["dataset"], "r") as f:
        pt = f["Profiling_traces/metadata"]["plaintext"][:]   # (50000, 16) uint8
        tr_ds = f["Profiling_traces/traces"]

        # 2a. Trace co byte giong het nhau giua train va val
        train_hashes = set()
        for i in train_idx:
            train_hashes.add(hashlib.sha256(bytes(tr_ds[int(i)])).digest())
        dup_trace_byte = sum(
            1 for i in val_idx
            if hashlib.sha256(bytes(tr_ds[int(i)])).digest() in train_hashes
        )
    print(f"Trace trung byte train-val: {dup_trace_byte}")

    # 2b. Plaintext
    pt_train = pt[train_idx]
    pt_val   = pt[val_idx]

    # plaintext[2] (byte quan trong nhat cho AES round 1)
    pt2_train_set = set(pt_train[:, 2].tolist())
    pt2_val_set   = set(pt_val[:, 2].tolist())
    pt2_chung = pt2_train_set & pt2_val_set
    print(f"Gia tri plaintext[2] co mat o ca train va val: {len(pt2_chung)}/256")

    # plaintext day du (16 byte): so trace trong val co plaintext trung plaintext bat ky trong train
    train_pt_full = {bytes(r) for r in pt_train}
    val_pt_dup = sum(1 for r in pt_val if bytes(r) in train_pt_full)
    print(f"Trace val co plaintext trung plaintext trong train: {val_pt_dup}")

    # 3. Xac nhan input mo hinh sach
    # Pipeline mac_dinh: zscore tren traces. Output la float32 array tu X (int8 traces).
    # Khong co buoc nao doc plaintext/key/mask/label tu h5.
    # Kiem tra: pipeline.py chi nhan X (mang trace), khong nhan metadata.
    preprocess_py = (ROOT / "src/preprocessing/pipeline.py").read_text(encoding="utf-8")
    forbidden = ["plaintext", "key", "mask", "label", "group_g1", "group_g2"]
    leak_in_pipeline = {kw: (kw in preprocess_py) for kw in forbidden}
    n_leak = sum(1 for v in leak_in_pipeline.values() if v)
    print(f"Tu khoa cam trong pipeline.py: {n_leak}")

    # 4. Tat ca ID trong val la unique (khong trung nhau trong noi bo val)
    n_dup_val = len(tid[split == "val"]) - len(id_val)
    n_dup_train = len(tid[split == "train"]) - len(id_train)
    print(f"Trung noi bo train: {n_dup_train}, val: {n_dup_val}")

    all_ok = (len(id_chung) == 0 and dup_trace_byte == 0 and val_pt_dup == 0
              and n_leak == 0 and n_dup_val == 0 and n_dup_train == 0)
    checks = [
        {
            "ten": "so_trace_id_trung_train_val",
            "gia_tri": len(id_chung),
            "dat": len(id_chung) == 0,
        },
        {
            "ten": "so_trace_trung_byte_train_val",
            "gia_tri": dup_trace_byte,
            "dat": dup_trace_byte == 0,
            "ghi_chu": "Dem trace trong val co chuoi 700 byte giong het it nhat mot trace trong train (SHA-256).",
        },
        {
            "ten": "so_plaintext_day_du_trung_train_val",
            "gia_tri": val_pt_dup,
            "dat": val_pt_dup == 0,
            "ghi_chu": (
                "So trace trong val co plaintext day du (16 byte) trung voi plaintext bat ky trong train. "
                "ASCAD fixed-key: 256 gia tri plaintext[2] chia deu ca hai tap la binh thuong, "
                "nhung khong co plaintext day du nao trung hoan toan."
            ),
        },
        {
            "ten": "tu_khoa_cam_trong_pipeline_py",
            "gia_tri": leak_in_pipeline,
            "dat": n_leak == 0,
        },
        {
            "ten": "so_id_trung_noi_bo_train",
            "gia_tri": n_dup_train,
            "dat": n_dup_train == 0,
        },
        {
            "ten": "so_id_trung_noi_bo_val",
            "gia_tri": n_dup_val,
            "dat": n_dup_val == 0,
        },
    ]
    n_dat = sum(1 for c in checks if c["dat"])
    out = {
        "task": "T20.2",
        "started_at": started,
        "finished_at": now(),
        "command": f"python -m src.qc.check_data_leak {cfg_path} {out_path}",
        "config_sha256": cfg_sha,
        "final_test_read": False,
        "checks": checks,
        "so_phep_dat": n_dat,
        "tong_phep": len(checks),
        "ket_luan": (
            "Khong phat hien ro du lieu. Train va val tach biet, pipeline khong bao gom metadata nhan."
            if all_ok else
            "Phat hien van de can xu ly truoc T23."
        ),
        "env": env(),
    }
    write_json(out_path, out)
    print(f"\nKet qua: {n_dat}/{len(out['checks'])} phep dat")
    print(out["ket_luan"])
    return 0 if all_ok else 1


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    raise SystemExit(run(sys.argv[1], sys.argv[2]))
