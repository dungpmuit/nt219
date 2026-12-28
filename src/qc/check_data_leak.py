#!/usr/bin/env python3
"""T20.2 · Kiem tra ro du lieu giua cac tap.

Kiem tra:
  1. Khong co trace_id trung nhau giua train va val.
  2. So plaintext[2] lap giua train va val.
  3. Xac nhan dau vao mo hinh (tu pipeline mac_dinh) khong bao gom plaintext/khoa/mask/nhan.

Dung:
    python -m src.qc.check_data_leak configs/e1.json experiments/logs/t20.2-data-leak.json
"""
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

    # 2. Plaintext[2] tu h5
    with h5py.File(ROOT / cfg["dataset"], "r") as f:
        pt = f["Profiling_traces/metadata"]["plaintext"][:]   # (50000, 16) uint8

    pt2_train = pt[split == "train", 2]
    pt2_val   = pt[split == "val",   2]
    unique_train = set(pt2_train.tolist())
    unique_val   = set(pt2_val.tolist())
    pt2_chung = unique_train & unique_val
    # so lan xuat hien: voi ASCAD fixed-key thi pt[2] chia deu 256 gia tri
    n_pt2_chung = len(pt2_chung)
    print(f"Gia tri plaintext[2] co mat o ca train va val: {n_pt2_chung}/256")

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

    all_ok = (len(id_chung) == 0 and n_leak == 0 and n_dup_val == 0 and n_dup_train == 0)
    out = {
        "task": "T20.2",
        "started_at": started,
        "finished_at": now(),
        "command": f"python -m src.qc.check_data_leak {cfg_path} {out_path}",
        "config_sha256": cfg_sha,
        "final_test_read": False,
        "checks": [
            {
                "ten": "so_trace_id_trung_train_val",
                "gia_tri": len(id_chung),
                "dat": len(id_chung) == 0,
            },
            {
                "ten": "so_gia_tri_plaintext2_chung_train_val",
                "gia_tri": n_pt2_chung,
                "dat": True,  # du lieu fixed-key nen plaintext quay lai → binh thuong
                "ghi_chu": (
                    "ASCAD fixed-key: 256 gia tri plaintext[2] chia deu ca train lan val la binh thuong, "
                    "vi khoa co dinh nen nguon entropy cua plaintext giong nhau. "
                    "Tiep theo can xac nhan mo hinh khong nhan plaintext lam input."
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
        ],
        "so_phep_dat": sum(1 for c in [] if True),  # filled below
        "ket_luan": "",
        "env": env(),
    }
    n_dat = sum(1 for c in out["checks"] if c["dat"])
    out["so_phep_dat"] = n_dat
    out["tong_phep"] = len(out["checks"])
    out["ket_luan"] = (
        "Khong phat hien ro du lieu. Train va val tach biet, pipeline khong bao gom metadata nhan."
        if all_ok else
        "Phat hien van de can xu ly truoc T23."
    )
    write_json(out_path, out)
    print(f"\nKet qua: {n_dat}/{len(out['checks'])} phep dat")
    print(out["ket_luan"])
    return 0 if all_ok else 1


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    raise SystemExit(run(sys.argv[1], sys.argv[2]))
