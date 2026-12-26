#!/usr/bin/env python3
"""E4: ablation tiền xử lý trên development, cùng split, cùng trace, cấu hình mô hình lấy từ E2/E3.

Dùng:  python -m src.run_ablation configs/ml_v1.json experiments/logs/ml
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

from src.baselines.welch import holm, welch
from src.data.dev import check_inputs, load_config
from src.evaluate import fast_auc
from src.preprocessing.pipeline import Pipeline
from src.runlog import env, now, write_csv, write_json
from src.train import fit, load_split


def main(cfg_path, out):
    out = Path(out)
    started = now()
    cfg, cfg_sha = load_config(cfg_path)
    check_inputs(cfg)
    d = load_split(cfg)
    ytr, yva = d["g1"][d["tr"]], d["g1"][d["va"]]
    chosen = {m: json.loads((out / f"{m}.json").read_text(encoding="utf-8"))["chosen"] for m in ("logreg", cfg["cnn_model"])}
    rows = []
    for name, steps in cfg["ablation"].items():
        t0 = time.time()
        pipe = Pipeline(steps)
        Xtr, Xva = pipe.fit_transform(d["X"][d["tr"]]), pipe.transform(d["X"][d["va"]])
        prep = time.time() - t0
        t, _, p = welch(Xtr, ytr)
        for model, seeds in (("logreg", cfg["seeds"][:1]), (cfg["cnn_model"], cfg["seeds"])):
            for seed in seeds:
                score, info, _ = fit(model, chosen[model], cfg, Xtr, ytr, Xva, yva, seed)
                rows.append([name, "+".join(steps), Xtr.shape[1], round(float(np.abs(t).max()), 3), int(holm(p, 0.05)[0].sum()), model, seed,
                             round(float(fast_auc(ytr, score(Xtr))), 5), round(float(fast_auc(yva, score(Xva))), 5), info["parameters"],
                             info["train_seconds"], round(prep / len(d["X"]) * 1e6, 2)])
                print(rows[-1], flush=True)
    write_csv(out / "ablation.csv", ["bien_the", "cac_buoc", "do_dai_dau_vao", "max_abs_t_train", "diem_holm_train", "mo_hinh", "seed", "train_auc",
                                     "val_auc", "tham_so", "giay_huan_luyen", "us_tien_xu_ly_moi_trace"], rows)
    write_json(out / "ablation.json", {"run_id": f"{cfg['id']}-ablation", "started_at": started, "finished_at": now(), "command": f"python -m src.run_ablation {cfg_path} {out}",
               "config_sha256": cfg_sha, "final_test_read": False, "chosen": chosen, "environment": env()})


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
