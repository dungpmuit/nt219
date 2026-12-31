#!/usr/bin/env python3
"""Tạo bằng chứng T29.1 từ các log validation đã khóa.

Lệnh chạy
    python -m src.make_t29_1 experiments/logs/ml experiments/logs/e3

Script chỉ đọc score của validation và các log chi phí đã có. Nó không mở
`final_test` và không ghi đè log huấn luyện của E2 hoặc E3.
"""
import json
import sys
from pathlib import Path

import numpy as np

from src.evaluate import bootstrap, ci, fast_auc
from src.runlog import now, write_csv, write_json


BASELINES = ("logreg", "rf", "mlp")
LABELS = {
    "logreg": "Logistic Regression",
    "rf": "Random Forest",
    "mlp": "MLP nông",
    "cnn_head": "1D-CNN cnn_head (E3)",
}


def load_score(path):
    z = np.load(path, allow_pickle=False)
    return z["scores"], z["y"], z["trace_id"]


def main(ml_dir, e3_dir):
    ml_dir, e3_dir = Path(ml_dir), Path(e3_dir)
    scores, y, trace_id = {}, None, None
    logs = {}
    for name in (*BASELINES, "cnn_head"):
        d = ml_dir if name in BASELINES else e3_dir
        scores[name], yy, ids = load_score(d / f"{name}_val_scores.npz")
        if y is None:
            y, trace_id = yy, ids
        else:
            if not np.array_equal(y, yy) or not np.array_equal(trace_id, ids):
                raise ValueError(f"split/trace_id không khớp cho {name}")
        logs[name] = json.loads((d / f"{name}.json").read_text(encoding="utf-8"))

    # Stratified bootstrap, cùng chỉ số lấy mẫu cho mọi seed và mô hình.
    n_boot = 2000
    keyed = {(name, i): scores[name][i] for name in scores for i in range(scores[name].shape[0])}
    boot = bootstrap(y, keyed, n_boot, 0)
    mean_boot = {
        name: np.mean([boot[name, i] for i in range(scores[name].shape[0])], axis=0)
        for name in scores
    }

    auc_rows = []
    for name in scores:
        aucs = [float(fast_auc(y, s)) for s in scores[name]]
        auc_rows.append([
            LABELS[name],
            "; ".join(f"{v:.6f}" for v in aucs),
            f"{np.mean(aucs):.6f}",
            f"{np.std(aucs, ddof=1):.6f}",
            f"{min(aucs):.6f}",
            f"{max(aucs):.6f}",
            len(aucs),
        ])

    pair_rows = []
    cnn_point = float(np.mean([fast_auc(y, s) for s in scores["cnn_head"]]))
    for base in BASELINES:
        base_point = float(np.mean([fast_auc(y, s) for s in scores[base]]))
        delta = mean_boot["cnn_head"] - mean_boot[base]
        lo, hi = ci(delta)
        pair_rows.append([
            LABELS["cnn_head"], LABELS[base],
            f"{cnn_point - base_point:.6f}", f"{lo:.6f}", f"{hi:.6f}",
        ])

    # Baseline costs are the existing controlled benchmark. E3 costs are the
    # three seed measurements in the new E3 log. Keep provenance explicit.
    old_cost = json.loads((ml_dir / "chi_phi_huan_luyen.json").read_text(encoding="utf-8"))
    controlled_path = e3_dir / "t29.1_baseline_cost.json"
    controlled = json.loads(controlled_path.read_text(encoding="utf-8")) if controlled_path.exists() else None
    controlled_by_name = {r["model"]: r for r in controlled["rows"]} if controlled else {}
    cost_rows = []
    old_by_label = {LABELS["logreg"]: "logreg", LABELS["rf"]: "rf", LABELS["mlp"]: "mlp"}
    for label, name in old_by_label.items():
        row = controlled_by_name.get(name, next(r for r in old_cost["rows"] if r["model"] == name))
        old_row = next(r for r in old_cost["rows"] if r["model"] == name)
        cost_rows.append([
            label, row["parameters"], row["train_seconds"],
            row.get("inference_us_per_trace"), old_row["rss_peak_mb"],
            "experiments/logs/e3/t29.1_baseline_cost.json; peak RSS from experiments/logs/ml/chi_phi_huan_luyen.json",
        ])
    seed_rows = logs["cnn_head"]["seeds"]
    cost_rows.append([
        LABELS["cnn_head"],
        int(np.mean([r["parameters"] for r in logs["cnn_head"]["grid"]])),
        round(float(np.mean([r["train_seconds"] for r in seed_rows])), 2),
        round(float(np.mean([r["inference_us_per_trace"] for r in seed_rows])), 2),
        round(float(np.mean([r["peak_rss_mb"] for r in seed_rows])), 2),
        "experiments/logs/e3/cnn_head.json (mean of seeds 0–2)",
    ])

    out_json = e3_dir / "t29.1_compare.json"
    write_json(out_json, {
        "task": "T29.1",
        "started_at": now(),
        "finished_at": now(),
        "command": "python -m src.make_t29_1 experiments/logs/ml experiments/logs/e3",
        "n_validation": int(len(y)),
        "n_bootstrap": n_boot,
        "bootstrap_seed": 0,
        "models": list(scores),
        "val_ids_sha256": logs["cnn_head"]["val_ids_sha256"],
        "baseline_config_sha256": old_cost["config_sha256"],
        "e3_config_sha256": logs["cnn_head"]["config_sha256"],
        "final_test_read": False,
        "auc_rows": auc_rows,
        "pair_rows": pair_rows,
        "cost_rows": cost_rows,
        "cost_note": "LR/RF/MLP train and inference were rerun on 2026-12-31 on the Windows development machine. Their peak RSS comes from the existing Linux benchmark because the Windows run did not expose resource.ru_maxrss. E3 CNN costs are from the 2026-12-30 E3 run. The provenance differs, so this table is a cost report and not a single-machine speed ranking.",
    })
    write_csv(e3_dir / "t29.1_auc.csv",
              ["model", "seed_auc", "mean_auc", "sd_auc", "min_auc", "max_auc", "n_seed"], auc_rows)
    write_csv(e3_dir / "t29.1_pairs.csv",
              ["model_1", "model_2", "delta_auc", "ci95_low", "ci95_high"], pair_rows)
    write_csv(e3_dir / "t29.1_cost.csv",
              ["model", "parameters", "train_seconds", "inference_us_per_trace", "peak_rss_mb", "source"], cost_rows)

    print(json.dumps({"json": str(out_json), "pairs": pair_rows, "costs": cost_rows}, ensure_ascii=False))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
