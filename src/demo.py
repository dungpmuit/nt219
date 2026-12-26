#!/usr/bin/env python3
"""T42.1: demo từ trace tới minh chứng, không cần mạng.

Dùng:  python -m src.demo [--n 2000] [--seed 0] [--shift 0] [--align] [--out demo_out]
Lấy ngẫu nhiên n trace validation (không dùng để cập nhật trọng số), kiểm tra dữ liệu, tiền xử lý bằng tham số
đã lưu, chạy kiểm định Welch + Holm, chấm điểm bằng mô hình đã lưu rồi vẽ hình.
--shift D giả lập lệch thời gian ngẫu nhiên 0..D-1 mẫu. --align căn chỉnh lại trước khi phân tích.
Khi dùng --shift, cần data/processed/roi800_dev.npz.
"""
import argparse
import json
import time
from pathlib import Path

import numpy as np

from src.baselines.welch import holm, welch
from src.data.dev import ROOT, check_inputs, load_config, load_dev
from src.evaluate import fast_auc
from src.plotstyle import BLUE, MUTED, ORANGE, plt, save
from src.preprocessing.pipeline import Pipeline, align, align_zscore
from src.run_robust import load_models

CFG, LOGS = "configs/ml_v1.json", ROOT / "experiments/logs/ml"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--shift", type=int, default=0)
    ap.add_argument("--align", action="store_true")
    ap.add_argument("--out", type=Path, default=Path("demo_out"))
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cfg, _ = load_config(ROOT / CFG)
    print("1. Kiểm tra SHA-256 của dữ liệu và manifest")
    check_inputs(cfg)
    d = load_dev(cfg)
    rng = np.random.default_rng(a.seed)
    pick = np.sort(rng.choice(np.where(d["split"] == "val")[0], a.n, replace=False))
    y1, y2 = d["g1"][pick], d["g2"][pick]
    print(f"   Đạt. Lấy {a.n} trace validation, A = {(y1 == 0).sum()}, B = {(y1 == 1).sum()}")

    print("2. Tiền xử lý")
    X = d["X"][pick]
    if a.shift:
        W = np.load(ROOT / "data/processed/roi800_dev.npz")["X"][pick]
        X = np.take_along_axis(W, rng.integers(0, a.shift, a.n)[:, None] + np.arange(700), 1)
        print(f"   Đã dịch ngẫu nhiên 0..{a.shift - 1} mẫu")
    z = np.load(LOGS / "checkpoints/preprocess.npz")
    pipe = Pipeline(["zscore"])
    pipe.params[0] = (z["mean"], z["std"])
    assert pipe.sha256() == json.loads((LOGS / "cnn_head.json").read_text(encoding="utf-8"))["preprocessing_sha256"]
    if a.align:
        Z = align_zscore(X, z["mean"], z["std"], 100)
        X = align(X.astype(np.float32), z["mean"], 100)
        print("   Đã căn chỉnh theo trace trung bình của train")
    else:
        Z = pipe.transform(X)

    print("3. Kiểm định Welch, Holm 0,05 trên 700 mẫu")
    T = {}
    for name, y in (("G1, bit đã mask", y1), ("G2, bit chưa mask", y2)):
        t, _, p = welch(X, y)
        T[name] = t
        n = int(holm(p, 0.05)[0].sum())
        print(f"   {name}: max |t| = {np.abs(t).max():.1f} tại mẫu {np.abs(t).argmax()}, {n} mẫu đạt -> {'có dấu hiệu' if n else 'chưa thấy dấu hiệu'} rò rỉ bậc 1")

    print("4. Mô hình đã lưu, seed 0")
    M = load_models(cfg, ["logreg", "mlp", "cnn_head"], LOGS)
    S = {}
    for m, label in (("logreg", "Logistic Regression"), ("mlp", "MLP nông"), ("cnn_head", "1D-CNN v1")):
        S[label] = M[m, 0](Z)
        print(f"   {label}: ROC-AUC = {fast_auc(y1, S[label]):.3f}")
    prob = 1 / (1 + np.exp(-S["1D-CNN v1"]))
    print("   Năm trace đầu (xác suất thuộc nhóm B theo CNN, nhóm thật):")
    for i in range(5):
        print(f"     {d['trace_id'][pick[i]]}  {prob[i]:.2f}  {'AB'[y1[i]]}")

    fig, ax = plt.subplots(1, 2, figsize=(9, 3.2), gridspec_kw={"width_ratios": [2, 1]})
    for (name, t), c, ls in zip(T.items(), (BLUE, ORANGE), ("-", "--")):
        ax[0].plot(t, color=c, ls=ls, lw=1.1, label=name)
    for s in (-1, 1):
        ax[0].axhline(s * 4.5, color=MUTED, lw=0.8, ls=":")
    ax[0].set(title="Kiểm định t theo mẫu", xlabel="Mẫu trong ROI", ylabel="t (B − A)", xlim=(0, 699))
    ax[0].legend(fontsize=8, loc="upper left")
    bins = np.linspace(0, 1, 26)
    for g, c, h in ((0, BLUE, "A"), (1, ORANGE, "B")):
        ax[1].hist(prob[y1 == g], bins=bins, histtype="step", color=c, lw=1.6, ls="-" if g == 0 else "--", label=f"Nhóm {h}")
    ax[1].set(title="Điểm của 1D-CNN v1", xlabel="Xác suất thuộc nhóm B", ylabel="Số trace")
    ax[1].set_ylim(0, ax[1].get_ylim()[1] * 1.25)
    ax[1].legend(fontsize=8, loc="upper center", ncol=2)
    save(fig, a.out / "demo.png")
    print(f"5. Đã lưu {a.out / 'demo.png'}. Tổng {time.time() - t0:.0f} giây. Final test không được đọc.")


if __name__ == "__main__":
    main()
