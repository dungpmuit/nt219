#!/usr/bin/env python3
"""T29.1: đo thời gian huấn luyện và bộ nhớ đỉnh, mỗi mô hình một tiến trình riêng, chạy lần lượt khi máy rảnh.

Dùng:  python -m src.measure_cost configs/ml_v1.json experiments/logs/ml
Huấn luyện lại cấu hình đã chọn với seed 0, nên cũng kiểm tra được ROC-AUC có lặp lại không.
"""
import json
import os
import platform
try:
    import resource  # chỉ có trên Linux/macOS
except ImportError:
    resource = None
import subprocess
import sys
from pathlib import Path

from src.data.dev import load_config
from src.runlog import env, now, write_csv, write_json

MODELS = ("logreg", "rf", "mlp", "cnn", "cnn_head")


def one(cfg_path, out, name):
    from src.evaluate import fast_auc
    from src.preprocessing.pipeline import Pipeline
    from src.train import fit, load_split
    cfg, _ = load_config(cfg_path)
    d = load_split(cfg)
    pipe = Pipeline(cfg["default_preprocessing"])
    Xtr, Xva = pipe.fit_transform(d["X"][d["tr"]]), pipe.transform(d["X"][d["va"]])
    ytr, yva = d["g1"][d["tr"]], d["g1"][d["va"]]
    del d["X"]
    j = json.loads((Path(out) / f"{name}.json").read_text(encoding="utf-8"))
    before = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 if resource else None
    score, info, _ = fit(name, j["chosen"], cfg, Xtr, ytr, Xva, yva, 0)
    return {"model": name, "parameters": info["parameters"], "epochs": info.get("epochs_run"), "train_seconds": info["train_seconds"],
            "rss_before_mb": round(before) if resource else None, "rss_peak_mb": info["peak_rss_mb"], "val_auc": float(fast_auc(yva, score(Xva))),
            "val_auc_logged": j["seeds"][0]["val"]["roc_auc"]}


def main(cfg_path, out):
    started, rows = now(), []
    for m in MODELS:
        r = subprocess.run([sys.executable, "-m", "src.measure_cost", "--one", cfg_path, out, m], capture_output=True, text=True, check=True)
        rows.append(json.loads(r.stdout.strip().splitlines()[-1]))
        print(rows[-1], flush=True)
    write_csv(Path(out) / "chi_phi_huan_luyen.csv", list(rows[0]), [list(r.values()) for r in rows])
    write_json(Path(out) / "chi_phi_huan_luyen.json", {"started_at": started, "finished_at": now(), "command": f"python -m src.measure_cost {cfg_path} {out}",
               "config_sha256": load_config(cfg_path)[1], "cpu_count": os.cpu_count(), "machine": platform.machine(), "final_test_read": False, "rows": rows, "environment": env()})


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "--one":
        print(json.dumps(one(*sys.argv[2:])))
    elif len(sys.argv) == 3:
        main(*sys.argv[1:])
    else:
        sys.exit(__doc__)
