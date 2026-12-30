#!/usr/bin/env python3
"""T29: so sánh các mô hình trên validation bằng bootstrap theo cặp, kèm chi phí đo lại khi máy rảnh.

Dùng:  python -m src.compare configs/ml_v1.json experiments/logs/ml
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

from src.data.dev import load_config
from src.evaluate import best_threshold, bootstrap, ci, fast_auc, metrics
from src.models import nets
from src.plotstyle import AQUA, BLUE, MUTED, ORANGE, YELLOW, plt, save
from src.runlog import env, now, write_csv, write_json

NAMES = {"logreg": "Logistic Regression", "rf": "Random Forest", "mlp": "MLP nông", "cnn": "1D-CNN v0", "cnn_head": "1D-CNN v1"}


def main(cfg_path, out):
    out = Path(out)
    started = now()
    cfg, cfg_sha = load_config(cfg_path)
    J, S = {}, {}
    for m in NAMES:
        J[m] = json.loads((out / f"{m}.json").read_text(encoding="utf-8"))
        z = np.load(out / f"{m}_val_scores.npz")
        S[m], y, ids = z["scores"], z["y"], z["trace_id"]
        assert len({j["val_ids_sha256"] for j in J.values()} | {J[m]["val_ids_sha256"]}) == 1
    # Mỗi mô hình: trung bình AUC của các seed. Bootstrap lấy lại trace, giữ nguyên các seed.
    B = bootstrap(y, {(m, i): s for m in S for i, s in enumerate(S[m])}, cfg["bootstrap"], 0)
    mean_b = {m: np.mean([B[m, i] for i in range(len(S[m]))], 0) for m in S}
    rows, pairs = [], []
    for m in NAMES:
        a = [fast_auc(y, s) for s in S[m]]
        met = [metrics(y, s, best_threshold(y, s)) for s in S[m]]
        r = J[m]["seeds"]
        rows.append([NAMES[m], json.dumps(J[m]["chosen"]), round(np.mean([x["train_auc"] for x in r]), 4), round(np.mean(a), 4), round(np.std(a, ddof=1), 4),
                     *(round(v, 4) for v in ci(mean_b[m])), round(np.mean([x["pr_auc"] for x in met]), 4), round(np.mean([x["balanced_accuracy"] for x in met]), 4)])
    write_csv(out / "so_sanh.csv", ["mo_hinh", "cau_hinh", "train_auc", "val_auc", "do_lech_chuan_seed", "ci95_duoi", "ci95_tren", "pr_auc", "balanced_accuracy"], rows)
    for a, b in (("mlp", "logreg"), ("rf", "logreg"), ("cnn", "logreg"), ("cnn", "mlp"), ("cnn_head", "logreg"), ("cnn_head", "mlp"), ("cnn_head", "cnn"), ("mlp", "rf")):
        d = mean_b[a] - mean_b[b]
        pairs.append([NAMES[a], NAMES[b], round(float(np.mean([fast_auc(y, s) for s in S[a]]) - np.mean([fast_auc(y, s) for s in S[b]])), 4), *(round(v, 4) for v in ci(d))])
    write_csv(out / "so_sanh_cap.csv", ["mo_hinh_1", "mo_hinh_2", "delta_auc", "ci95_duoi", "ci95_tren"], pairs)

    # Chi phí suy luận: một luồng CPU, lô 2048, lấy trung vị 7 lần
    torch.set_num_threads(1)
    X = torch.randn(len(y), 700)
    cost = []
    for m in ("mlp", "cnn", "cnn_head"):
        p = J[m]["chosen"]
        net = getattr(nets, m)(700, p.get("hidden") or p["filters"], cfg["neural"]["dropout"])
        net.load_state_dict(torch.load(out / "checkpoints" / f"{m}_seed0.pt"))
        net.eval()
        ts = []
        with torch.inference_mode():
            for _ in range(7):
                t = time.perf_counter()
                for b in X.split(2048):
                    net(b)
                ts.append(time.perf_counter() - t)
        cost.append([NAMES[m], nets.count(net), round(np.median(ts) / len(X) * 1e6, 2)])
    w = np.load(out / "checkpoints" / "logreg_seed0.npz")
    Xn, ts = X.numpy().astype(np.float64), []
    for _ in range(7):
        t = time.perf_counter()
        Xn @ w["coef"] + w["intercept"]
        ts.append(time.perf_counter() - t)
    cost.insert(0, [NAMES["logreg"], 701, round(np.median(ts) / len(X) * 1e6, 2)])
    write_csv(out / "chi_phi.csv", ["mo_hinh", "tham_so", "us_suy_luan_moi_trace"], cost)
    write_json(out / "so_sanh.json", {"started_at": started, "finished_at": now(), "command": f"python -m src.compare {cfg_path} {out}", "config_sha256": cfg_sha, "n_val": len(y),
               "bootstrap": cfg["bootstrap"], "final_test_read": False, "environment": env()})

    fig, ax = plt.subplots(figsize=(6.4, 3))
    one = json.loads((out / "checks.json").read_text(encoding="utf-8"))["one_sample_threshold"]["roc_auc"]
    for i, r in enumerate(rows[::-1]):
        ax.plot([r[5], r[6]], [i, i], color=BLUE, lw=2)
        ax.plot(r[3], i, "o", color=BLUE, ms=7)
        ax.text(r[6] + 0.004, i, f"{r[3]:.3f}".replace(".", ","), va="center", fontsize=8)
    ax.axvline(one, color=ORANGE, lw=1.2, ls="--")
    ax.text(one, len(rows) - 0.45, f"một mẫu: {one:.3f}".replace(".", ","), color=MUTED, fontsize=8, ha="center")
    ax.set_yticks(range(len(rows)), [r[0] for r in rows[::-1]])
    ax.set(xlabel="ROC-AUC trên validation, khoảng tin cậy 95%", xlim=(0.58, 0.8), ylim=(-0.5, len(rows) - 0.2))
    ax.grid(axis="y", visible=False)
    save(fig, out / "hinh1_so_sanh.png")

    fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.7), sharey=True)
    for a, m in zip(ax, ("mlp", "cnn", "cnn_head")):
        h = np.array(J[m]["seeds"][0]["history"])
        a.plot(h[:, 0], h[:, 1], color=ORANGE, ls="--", label="Loss train")
        a.plot(h[:, 0], h[:, 2], color=BLUE, label="ROC-AUC validation")
        a.axvline(J[m]["seeds"][0]["best_epoch"], color=MUTED, lw=0.8, ls=":")
        a.set(title=NAMES[m], xlabel="Epoch")
    ax[0].legend(fontsize=7)
    save(fig, out / "hinh2_duong_hoc.png")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
