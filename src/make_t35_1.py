#!/usr/bin/env python3
"""Bổ sung bằng chứng T35.1 cho kiểm tra trôi theo chỉ số trace.

Lệnh chạy
    python -m src.make_t35_1 configs/ml_v1.json experiments/logs/ml

Chỉ dùng development split. `final_test` không được mở.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

from src.baselines.welch import holm, welch
from src.data.dev import check_inputs, load_config
from src.train import load_split
from src.runlog import env, now, write_csv, write_json


def main(cfg_path, out_dir):
    out = Path(out_dir)
    cfg, cfg_sha = load_config(cfg_path)
    check_inputs(cfg)
    d = load_split(cfg)
    half = 25_000
    rows = []

    auc_rows = list(csv.DictReader((out / "e5_thu.csv").open(encoding="utf-8")))
    for train_half in (0, 1):
        train_idx = d["tr"][(d["tr"] >= half) == bool(train_half)]
        same_idx = d["va"][(d["va"] >= half) == bool(train_half)]
        other_idx = d["va"][(d["va"] >= half) != bool(train_half)]
        t_train, _, p_train = welch(d["X"][train_idx], d["g1"][train_idx])
        t_same, _, p_same = welch(d["X"][same_idx], d["g1"][same_idx])
        t_other, _, p_other = welch(d["X"][other_idx], d["g1"][other_idx])

        def auc(model, target_half):
            muc = f"train nửa {train_half + 1}, val nửa {target_half + 1}"
            vals = [float(r["val_auc"]) for r in auc_rows
                    if r["phep_thu"] == "nua_chi_so" and r["muc"] == muc and r["mo_hinh"] == model]
            return vals

        for model in ("logreg", "mlp"):
            same_vals, other_vals = auc(model, train_half), auc(model, 1 - train_half)
            # Logistic Regression has one seed, MLP has three. Keep every value.
            for target_half, vals, t_eval, p_eval in ((train_half, same_vals, t_same, p_same),
                                                       (1 - train_half, other_vals, t_other, p_other)):
                for seed, value in enumerate(vals if model == "mlp" else vals[:1]):
                    rows.append([
                        f"train nửa {train_half + 1}, val nửa {target_half + 1}",
                        len(train_idx), len(same_idx if target_half == train_half else other_idx),
                        round(float(np.abs(t_train).max()), 4), int(holm(p_train, 0.05)[0].sum()),
                        round(float(np.abs(t_eval).max()), 4), int(holm(p_eval, 0.05)[0].sum()),
                        model, seed, value,
                    ])

    out_csv = out / "t35.1_index_split.csv"
    write_csv(out_csv, ["direction", "n_train", "n_eval", "max_abs_t_train", "holm_train",
                        "max_abs_t_eval", "holm_eval", "model", "seed", "auc_eval"], rows)
    write_json(out / "t35.1_index_split.json", {
        "task": "T35.1",
        "started_at": now(),
        "finished_at": now(),
        "command": f"python -m src.make_t35_1 {cfg_path} {out}",
        "config_sha256": cfg_sha,
        "split_boundary_trace_index": half,
        "trace_index_is_session_id": False,
        "final_test_read": False,
        "rows": len(rows),
        "environment": env(),
    })
    print(json.dumps({"csv": str(out_csv), "rows": len(rows)}, ensure_ascii=False))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
