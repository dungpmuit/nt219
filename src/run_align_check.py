#!/usr/bin/env python3
"""Thử thêm cho T34: căn chỉnh rồi dùng nguyên mô hình cũ, trên validation. Không nằm trong config đã khóa.

Dùng:  python -m src.run_align_check configs/ml_v1.json configs/e5_rehearsal.json experiments/logs/ml/can_chinh_mo_hinh_cu.csv
"""
import sys

import numpy as np

from src.data.dev import ROOT, check_inputs, load_config
from src.evaluate import fast_auc
from src.preprocessing.pipeline import align, align_zscore
from src.run_robust import load_models
from src.runlog import write_csv
from src.train import load_split


def main(cfg_path, e5_path, out):
    cfg, _ = load_config(cfg_path)
    e5, _ = load_config(e5_path)
    check_inputs(cfg)
    logs = ROOT / "experiments/logs/ml"
    d = load_split(cfg)
    va, y = d["va"], d["g1"][d["va"]]
    z = np.load(logs / "checkpoints/preprocess.npz")
    mean, std = z["mean"], z["std"]
    M = load_models(cfg, e5["models"], logs)
    W = np.load(ROOT / "data/processed/roi800_dev.npz")["X"][va]
    rows = []
    for D in e5["shift_D"]:
        for ns in e5["shift_seeds"][:1 if D == 0 else None]:
            r = np.random.default_rng(ns).integers(0, max(D, 1), len(va))
            X = np.take_along_axis(W, r[:, None] + np.arange(700), 1).astype(np.float32)
            V = {"khong_can_chinh": (X - mean) / std, "can_chinh_bien_lap": (align(X, mean, 100) - mean) / std, "can_chinh_bien_0": align_zscore(X, mean, std, 100)}
            rows += [[D, ns, k, m, s, round(float(fast_auc(y, f(Z))), 5)] for k, Z in V.items() for (m, s), f in M.items()]
    write_csv(out, ["D", "seed_dich", "xu_ly", "mo_hinh", "seed_mo_hinh", "val_auc"], rows)
    for D in e5["shift_D"]:
        for k in ("khong_can_chinh", "can_chinh_bien_lap", "can_chinh_bien_0"):
            print(D, k, {m: round(float(np.mean([r[5] for r in rows if r[0] == D and r[2] == k and r[3] == m])), 4) for m in e5["models"]})


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
