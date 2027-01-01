#!/usr/bin/env python3
"""T31.1: Phân tích lỗi validation và phần đóng góp phi tuyến của CNN.

Tạo bằng chứng từ log E2/E3 có sẵn (không huấn luyện lại).
Log: experiments/logs/ml/t31.1_error.json
"""
import json
from pathlib import Path

import numpy as np

from src.runlog import env, now, write_json


def main(out_dir: str = "experiments/logs/ml"):
    out = Path(out_dir)
    started = now()

    # Load val scores
    models_names = ["logreg", "rf", "mlp", "cnn_head"]
    npz = {}
    for m in models_names:
        d = np.load(out / f"{m}_val_scores.npz")
        npz[m] = {"scores": d["scores"], "y": d["y"], "trace_id": d["trace_id"]}

    y_true = npz["logreg"]["y"]
    n = int(len(y_true))

    # Thresholds from logs
    thresholds = {}
    val_aucs = {}
    configs_sha = None
    for m in models_names:
        lg = json.loads((out / f"{m}.json").read_text(encoding="utf-8"))
        s0 = [s for s in lg["seeds"] if s["seed"] == 0][0]
        thresholds[m] = float(s0["val"]["threshold"])
        val_aucs[m] = float(s0["val"]["roc_auc"])
        if configs_sha is None:
            configs_sha = lg.get("config_sha256", "")

    # Confusion matrix seed 0
    preds = {}
    confusion = {}
    for m in models_names:
        score = npz[m]["scores"][0]
        pred = (score >= thresholds[m]).astype(int)
        preds[m] = pred
        tp = int(((pred == 1) & (y_true == 1)).sum())
        fp = int(((pred == 1) & (y_true == 0)).sum())
        tn = int(((pred == 0) & (y_true == 0)).sum())
        fn = int(((pred == 0) & (y_true == 1)).sum())
        confusion[m] = {
            "tp": tp, "fp": fp, "tn": tn, "fn": fn,
            "error_rate": round((fp + fn) / n, 6),
        }

    # Agreement
    agree4 = int(np.sum(
        (preds["logreg"] == preds["rf"])
        & (preds["rf"] == preds["mlp"])
        & (preds["mlp"] == preds["cnn_head"])
    ))
    cnn_uniq = int(np.sum(
        (preds["cnn_head"] == y_true)
        & (preds["mlp"] != y_true)
        & (preds["logreg"] != y_true)
        & (preds["rf"] != y_true)
    ))
    cnn_lr = int(np.sum((preds["cnn_head"] == y_true) & (preds["logreg"] != y_true)))
    cnn_mlp = int(np.sum((preds["cnn_head"] == y_true) & (preds["mlp"] != y_true)))
    lr_cnn = int(np.sum((preds["logreg"] == y_true) & (preds["cnn_head"] != y_true)))
    both_cnn_lr = int(np.sum((preds["logreg"] != y_true) & (preds["cnn_head"] != y_true)))
    cnn_wrong_lr_mlp = int(np.sum(
        (preds["cnn_head"] != y_true) & (preds["logreg"] == y_true) & (preds["mlp"] == y_true)
    ))

    # CNN error analysis
    cnn_scores = npz["cnn_head"]["scores"][0]
    cnn_thr = float(thresholds["cnn_head"])
    fp_idx = np.where((preds["cnn_head"] == 1) & (y_true == 0))[0]
    fn_idx = np.where((preds["cnn_head"] == 0) & (y_true == 1))[0]
    tp_idx = np.where((preds["cnn_head"] == 1) & (y_true == 1))[0]
    tn_idx = np.where((preds["cnn_head"] == 0) & (y_true == 0))[0]
    correct_mask = preds["cnn_head"] == y_true
    wrong_mask = ~correct_mask
    dist_thr = np.abs(cnn_scores - cnn_thr)

    # One-sample baseline (T22.1) from checks.json
    one_sample = None
    checks_path = out / "checks.json"
    if checks_path.exists():
        chk = json.loads(checks_path.read_text(encoding="utf-8"))
        os_b = chk.get("one_sample_threshold")
        if os_b:
            one_sample = {
                "sample": int(os_b["sample"]),
                "roc_auc": round(float(os_b["roc_auc"]), 6),
                "pr_auc": round(float(os_b["pr_auc"]), 6),
                "balanced_accuracy": round(float(os_b["balanced_accuracy"]), 6),
                "cnn_seed0_minus_one_sample_auc": round(float(val_aucs["cnn_head"] - os_b["roc_auc"]), 6),
            }

    # val_ids_sha256 from T29.1 compare
    e3_dir = Path("experiments/logs/e3")
    val_ids_sha = ""
    if (e3_dir / "t29.1_compare.json").exists():
        cmp = json.loads((e3_dir / "t29.1_compare.json").read_text(encoding="utf-8"))
        val_ids_sha = cmp.get("val_ids_sha256", "")

    result = {
        "task": "T31.1",
        "started_at": now(),
        "finished_at": now(),
        "command": "python -m src.make_t31_1 experiments/logs/ml experiments/logs/e3",
        "config_sha256": configs_sha,
        "final_test_read": False,
        "n_validation": n,
        "val_ids_sha256": val_ids_sha,
        "seed": 0,
        "thresholds": {m: round(thresholds[m], 6) for m in models_names},
        "val_auc_seed0": {m: round(val_aucs[m], 6) for m in models_names},
        "one_sample_baseline": one_sample,
        "confusion_seed0": confusion,
        "agreement": {
            "agree_all4": agree4,
            "agree_all4_pct": round(agree4 / n * 100, 2),
            "cnn_uniquely_right": cnn_uniq,
            "cnn_right_lr_wrong": cnn_lr,
            "cnn_right_mlp_wrong": cnn_mlp,
            "lr_right_cnn_wrong": lr_cnn,
            "both_cnn_lr_wrong": both_cnn_lr,
            "cnn_wrong_lr_mlp_right": cnn_wrong_lr_mlp,
        },
        "cnn_error_analysis": {
            "correct_count": int(correct_mask.sum()),
            "wrong_count": int(wrong_mask.sum()),
            "tp_score_mean": round(float(cnn_scores[tp_idx].mean()), 4),
            "tn_score_mean": round(float(cnn_scores[tn_idx].mean()), 4),
            "fp_count": len(fp_idx),
            "fn_count": len(fn_idx),
            "fp_score_mean": round(float(cnn_scores[fp_idx].mean()), 4),
            "fn_score_mean": round(float(cnn_scores[fn_idx].mean()), 4),
            "correct_dist_mean": round(float(dist_thr[correct_mask].mean()), 4),
            "correct_dist_median": round(float(np.median(dist_thr[correct_mask])), 4),
            "wrong_dist_mean": round(float(dist_thr[wrong_mask].mean()), 4),
            "wrong_dist_median": round(float(np.median(dist_thr[wrong_mask])), 4),
            "cnn_thr": round(cnn_thr, 6),
        },
        "environment": env(),
    }

    out_path = Path(out_dir) / "t31.1_error.json"
    Path(out_path).write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )
    print(f"Written: {out_path}")
    print(f"  agree4={agree4}/{n} ({round(agree4/n*100,1)}%)")
    print(f"  cnn_uniq={cnn_uniq}")
    print(f"  cnn+lr both wrong={both_cnn_lr}")
    print(f"  err rates: {confusion}")


if __name__ == "__main__":
    import sys
    ml_dir = sys.argv[1] if len(sys.argv) > 1 else "experiments/logs/ml"
    main(ml_dir)
