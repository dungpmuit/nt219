#!/usr/bin/env python3
"""E5 (thử trên validation): nhiễu Gauss, dịch thời gian và chia nửa theo chỉ số trace.

Dùng:  python -m src.run_robust configs/ml_v1.json configs/e5_rehearsal.json experiments/logs/ml
"""
import json
import sys
from pathlib import Path

import numpy as np
import torch

from src.data.dev import ROOT, check_inputs, load_config, sha256
from src.evaluate import fast_auc
from src.models import nets
from src.plotstyle import AQUA, BLUE, MUTED, ORANGE, plt, save
from src.preprocessing.pipeline import Pipeline
from src.train import _torch_scores, fit, load_split
from src.runlog import env, now, write_csv, write_json


def load_models(cfg, names, out):
    M = {}
    for m in names:
        j = json.loads((out / f"{m}.json").read_text(encoding="utf-8"))
        for r in j["seeds"]:
            p = out / "checkpoints" / r["checkpoint"]
            assert sha256(p) == r["checkpoint_sha256"]
            if m == "logreg":
                z = np.load(p)
                M[m, r["seed"]] = lambda X, z=dict(z): X @ z["coef"] + z["intercept"]
                break  # mọi seed cho cùng nghiệm
            net = getattr(nets, m)(700, r["params"].get("hidden") or r["params"]["filters"], cfg["neural"]["dropout"])
            net.load_state_dict(torch.load(p))
            M[m, r["seed"]] = lambda X, n=net: _torch_scores(n, X)
    return M


def main(cfg_path, e5_path, out):
    out = Path(out)
    started = now()
    cfg, cfg_sha = load_config(cfg_path)
    e5, e5_sha = load_config(e5_path)
    check_inputs(cfg)
    d = load_split(cfg)
    tr, va, yva = d["tr"], d["va"], d["g1"][d["va"]]
    pipe = Pipeline(cfg["default_preprocessing"])
    Xtr = pipe.fit_transform(d["X"][tr])
    M = load_models(cfg, e5["models"], out)
    ref = {k: f(pipe.transform(d["X"][va])) for k, f in M.items()}
    for (m, s), v in ref.items():  # nạp lại checkpoint phải ra đúng điểm đã lưu
        saved = np.load(out / f"{m}_val_scores.npz")["scores"][cfg["seeds"].index(s)]
        assert np.allclose(v, saved, atol=1e-4), (m, s)
    rows = []

    sd = d["X"][tr].astype(np.float32).std(0)
    for k in e5["noise_k"]:
        for ns in e5["noise_seeds"][:1 if k == 0 else None]:
            X = d["X"][va].astype(np.float32) + k * sd * np.random.default_rng(ns).standard_normal((len(va), 700), dtype=np.float32)
            Z = pipe.transform(X)
            rows += [["nhieu", k, ns, m, s, round(float(fast_auc(yva, f(Z))), 5)] for (m, s), f in M.items()]

    W = np.load(ROOT / "data/processed/roi800_dev.npz")["X"]
    assert (W[:, :700] == d["X"]).all()
    for D in e5["shift_D"]:
        for ns in e5["shift_seeds"][:1 if D == 0 else None]:
            r = np.random.default_rng(ns).integers(0, max(D, 1), len(va))
            Z = pipe.transform(np.take_along_axis(W[va], r[:, None] + np.arange(700), 1))
            rows += [["dich", D, ns, m, s, round(float(fast_auc(yva, f(Z))), 5)] for (m, s), f in M.items()]

    # T35.1: huấn luyện ở một nửa chỉ số, đánh giá validation của nửa kia và nửa cùng phía
    half = 25_000
    for m in ("logreg", "mlp"):
        p = json.loads((out / f"{m}.json").read_text(encoding="utf-8"))["chosen"]
        for a in (0, 1):
            t = tr[(tr >= half) == a]
            pp = Pipeline(cfg["default_preprocessing"])
            A = pp.fit_transform(d["X"][t])
            same, other = va[(va >= half) == a], va[(va >= half) != a]
            B, C = pp.transform(d["X"][same]), pp.transform(d["X"][other])
            for s in cfg["seeds"][:1 if m == "logreg" else None]:
                score = fit(m, p, cfg, A, d["g1"][t], B, d["g1"][same], s)[0]
                rows.append(["nua_chi_so", f"train nửa {a + 1}, val nửa {a + 1}", 0, m, s, round(float(fast_auc(d["g1"][same], score(B))), 5)])
                rows.append(["nua_chi_so", f"train nửa {a + 1}, val nửa {2 - a}", 0, m, s, round(float(fast_auc(d["g1"][other], score(C))), 5)])
    write_csv(out / "e5_thu.csv", ["phep_thu", "muc", "seed_nhieu", "mo_hinh", "seed_mo_hinh", "val_auc"], rows)
    write_json(out / "e5_thu.json", {"run_id": e5["id"], "started_at": started, "finished_at": now(), "config_sha256": cfg_sha, "e5_config_sha256": e5_sha,
               "command": f"python -m src.run_robust {cfg_path} {e5_path} {out}", "final_test_read": False, "environment": env()})

    fig, ax = plt.subplots(1, 2, figsize=(7.2, 3), sharey=True)
    names = {"logreg": "Logistic Regression", "mlp": "MLP nông", "cnn_head": "1D-CNN v1"}
    for a, kind, xl in ((ax[0], "nhieu", "Mức nhiễu k (lần độ lệch chuẩn)"), (ax[1], "dich", "Độ dịch tối đa D (mẫu)")):
        for (m, n), c, mk in zip(names.items(), (ORANGE, AQUA, BLUE), "s^o"):
            lv = sorted({r[1] for r in rows if r[0] == kind})
            v = [[r[5] for r in rows if r[0] == kind and r[1] == x and r[3] == m] for x in lv]
            a.errorbar(lv, [np.mean(q) for q in v], yerr=[np.std(q) for q in v], color=c, marker=mk, ms=5, label=n, lw=1.4)
        a.axhline(0.5, color=MUTED, lw=0.8, ls="--")
        a.set(xlabel=xl)
    ax[0].set(ylabel="ROC-AUC validation", title="Nhiễu Gauss")
    ax[1].set(title="Dịch thời gian")
    ax[1].legend(fontsize=8)
    save(fig, out / "hinh3_e5_thu.png")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
