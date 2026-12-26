#!/usr/bin/env python3
"""M1 (T08.2): đối sách hiding mô phỏng bằng dịch cửa sổ, dùng hai bản desync chính thức của ASCAD, trên development.

Dùng:  python -m src.run_m1 configs/ml_v1.json experiments/logs/ml
"""
import json
import sys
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
    for v in cfg["desync"].values():
        check_inputs({**cfg, **v})
    base = load_split(cfg)
    tr, va = base["tr"], base["va"]
    ytr, yva = base["g1"][tr], base["g1"][va]
    chosen = {m: json.loads((out / f"{m}.json").read_text(encoding="utf-8"))["chosen"] for m in ("logreg", cfg["cnn_model"])}
    pipe0 = Pipeline(["zscore"])
    A, B = pipe0.fit_transform(base["X"][tr]), pipe0.transform(base["X"][va])
    ref_models = [(m, s, fit(m, chosen[m], cfg, A, ytr, B, yva, s)[0]) for m, seeds in (("logreg", [0]), (cfg["cnn_model"], cfg["seeds"])) for s in seeds]
    rows, stat = [], []

    def e1(D, kind, X):
        t, _, p = welch(X, np.concatenate([ytr, yva]))
        stat.append([D, kind, round(float(np.abs(t).max()), 3), int(np.abs(t).argmax()), int(holm(p, 0.05)[0].sum())])
        print(stat[-1], flush=True)

    e1(0, "goc", np.concatenate([base["X"][tr], base["X"][va]]))
    for m, s, score in ref_models:
        rows.append([0, "goc", "huan_luyen_tren_goc", m, s, round(float(fast_auc(yva, score(B))), 5)])
    for D in cfg["desync"]:
        d = load_split(cfg, D)
        assert (d["trace_id"] == base["trace_id"]).all()
        Xt, Xv = d["X"][tr], d["X"][va]
        e1(int(D), "dich", np.concatenate([Xt, Xv]))
        p0 = pipe0.transform(Xv)
        for m, s, score in ref_models:
            rows.append([int(D), "dich", "huan_luyen_tren_goc", m, s, round(float(fast_auc(yva, score(p0))), 5)])
        for kind, steps in (("dich", ["zscore"]), ("dich_roi_can_chinh", [f"align_{D}", "zscore"])):
            pipe = Pipeline(steps)
            a, b = pipe.fit_transform(Xt), pipe.transform(Xv)
            if kind != "dich":
                e1(int(D), kind, np.concatenate([a, b]))
            for m, seeds in (("logreg", [0]), (cfg["cnn_model"], cfg["seeds"])):
                for s in seeds:
                    rows.append([int(D), kind, "huan_luyen_lai", m, s, round(float(fast_auc(yva, fit(m, chosen[m], cfg, a, ytr, b, yva, s)[0](b))), 5)])
                    print(rows[-1], flush=True)
    write_csv(out / "m1_t.csv", ["D", "du_lieu", "max_abs_t", "mau", "diem_holm"], stat)
    write_csv(out / "m1_auc.csv", ["D", "du_lieu_danh_gia", "cach_huan_luyen", "mo_hinh", "seed", "val_auc"], rows)
    write_json(out / "m1.json", {"run_id": f"{cfg['id']}-m1", "started_at": started, "finished_at": now(), "command": f"python -m src.run_m1 {cfg_path} {out}",
               "config_sha256": cfg_sha, "final_test_read": False, "chosen": chosen, "environment": env()})


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
