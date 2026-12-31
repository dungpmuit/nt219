"""T23.2: So sánh trọng số LR với đường t G1 tính trên train, và phụ thuộc trọng số vào mức phạt L2.

Dang:  python -m src.qc.compare_weights_t configs/ml.json experiments/logs/ml/checkpoints/logreg_seed0.npz report/T23.2
"""
import json
import sys
from pathlib import Path

import numpy as np

import src.plotstyle as ps  # noqa: F401 — đặt rcParams
import matplotlib.pyplot as plt
from scipy.stats import pearsonr, spearmanr
from sklearn.linear_model import LogisticRegression

from src.baselines.welch import holm, regions, welch
from src.data.dev import load_config
from src.evaluate import fast_auc
from src.runlog import env, now, write_json
from src.train import load_split
from src.preprocessing.pipeline import Pipeline

ALPHA = 0.05


def fit_lr(C, Xtr, ytr):
    """LogisticRegression tuong thich hai API sklearn (alpha hoac C)."""
    try:
        m = LogisticRegression(alpha=1 / C, max_iter=3000, random_state=0)
    except TypeError:
        m = LogisticRegression(C=C, max_iter=3000, random_state=0)
    return m.fit(Xtr, ytr)


def holm_mask_stats(coef, t, sig):
    regions_ = regions(sig)
    top10 = np.argsort(np.abs(coef))[-10:][::-1].tolist()
    mean_in = float(np.abs(coef[sig]).mean())
    mean_out = float(np.abs(coef[~sig]).mean())
    return {
        "pearson_coef_vs_t": round(float(pearsonr(coef, t)[0]), 4),
        "pearson_abs": round(float(pearsonr(np.abs(coef), np.abs(t))[0]), 4),
        "spearman_abs": round(float(spearmanr(np.abs(coef), np.abs(t)).statistic), 4),
        "lag1_autocorr_coef": round(float(np.corrcoef(coef[:-1], coef[1:])[0, 1]), 4),
        "lag1_autocorr_t": round(float(np.corrcoef(t[:-1], t[1:])[0, 1]), 4),
        "mean_abs_coef_in_holm": round(mean_in, 6),
        "mean_abs_coef_out_holm": round(mean_out, 6),
        "ratio_in_vs_out": round(mean_in / mean_out, 2),
        "n_holm_samples": int(sig.sum()),
        "holm_regions": [[int(a), int(b)] for a, b in regions_],
        "top10_abs_coef_idx": top10,
        "coef_max": round(float(coef.max()), 6),
        "coef_min": round(float(coef.min()), 6),
        "coef_max_abs": round(float(np.abs(coef).max()), 6),
    }


def main(cfg_path, npz_path, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    started = now()
    cfg, cfg_sha = load_config(cfg_path)
    d = load_split(cfg)
    pipe = Pipeline(cfg["default_preprocessing"])
    Xtr, Xva = pipe.fit_transform(d["X"][d["tr"]]), pipe.transform(d["X"][d["va"]])
    ytr, yva = d["g1"][d["tr"]], d["g1"][d["va"]]

    # Duong t cua E1 tinh tren train (cung split can bang voi E2/T23.1)
    t, df_, p = welch(d["X"][d["tr"]], ytr)
    sig, p_adj = holm(p, ALPHA)

    coef = np.load(npz_path)["coef"].astype(np.float64)
    stats = {
        "task": "T23.2",
        "t_source": "train",
        "n_train": int(len(d["tr"])),
        "holm_alpha": ALPHA,
        "max_abs_t": round(float(np.abs(t).max()), 4),
        "sample_at_max_abs_t": int(np.abs(t).argmax()),
        **holm_mask_stats(coef, t, sig),
    }

    # Phu thuoc trong so vao muc phat L2: quet lai tung C trong luoi
    sweep = []
    for c in [g["C"] for g in cfg["grids"]["logreg"]]:
        m = fit_lr(c, Xtr, ytr)
        w = m.coef_.ravel().astype(np.float64)
        s = Xva @ w + float(np.ravel(m.intercept_)[0])
        sweep.append({
            "C": c,
            "max_abs_coef": round(float(np.abs(w).max()), 6),
            "l2_norm": round(float(np.sqrt((w ** 2).sum())), 6),
            "pearson_coef_vs_t": round(float(pearsonr(w, t)[0]), 4),
            "val_auc": round(float(fast_auc(yva, s)), 4),
        })
    stats["l2_sweep"] = sweep
    # Do nhat quan giua coef checkpoint va coef quet lai tai C duoc chon trong E2
    chosen_c = max(sweep, key=lambda s_: s_["val_auc"])["C"]
    stats["chosen_c_for_consistency"] = chosen_c
    stats["checkpoint_consistency_pearson"] = round(
        float(pearsonr(fit_lr(chosen_c, Xtr, ytr).coef_.ravel(), coef)[0]), 4)

    # Hinh 1: duong t (train) va trong so LR canh nhau
    x = np.arange(len(coef))
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 5), sharex=True)
    ax1.plot(x, t, color=ps.BLUE, lw=0.9, label="t Welch G1 (train)")
    for a, b in [tuple(r) for r in stats["holm_regions"]]:
        ax1.axvspan(a, b, color=ps.ORANGE, alpha=0.25, label="Đạt Holm" if a == stats["holm_regions"][0][0] else None)
    ax1.axhline(0, color=ps.MUTED, lw=0.5, ls="--")
    ax1.set_ylabel("Thống kê t (G1, train)")
    ax1.legend(fontsize=8)
    pos = coef >= 0
    ax2.bar(x[pos], coef[pos], color=ps.BLUE, width=1.0, alpha=0.8, label="coef > 0")
    ax2.bar(x[~pos], coef[~pos], color=ps.ORANGE, width=1.0, alpha=0.8, label="coef < 0")
    for a, b in [tuple(r) for r in stats["holm_regions"]]:
        ax2.axvspan(a, b, color=ps.ORANGE, alpha=0.15)
    ax2.axhline(0, color=ps.MUTED, lw=0.5, ls="--")
    ax2.set_xlabel("Chỉ số mẫu (0–699)")
    ax2.set_ylabel("Trọng số LR (C=0.001)")
    ax2.legend(fontsize=8)
    ax1.set_title("T23.2 · Trọng số LR so với đường t G1 tính trên train")
    ps.save(fig, out_dir / "hinh1_coef_vs_t.png")

    # Hinh 2: scatter |coef| vs |t|
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.scatter(np.abs(t), np.abs(coef), s=4, alpha=0.4, color=ps.BLUE, rasterized=True)
    top10 = np.array(stats["top10_abs_coef_idx"])
    ax.scatter(np.abs(t[top10]), np.abs(coef[top10]), s=18, color=ps.ORANGE, label="Top 10 |coef|", zorder=5)
    for i in top10:
        ax.annotate(str(int(i)), (abs(t[i]), abs(coef[i])), textcoords="offset points", xytext=(3, 2), fontsize=6)
    ax.set_xlabel("|t| Welch G1 (train)")
    ax.set_ylabel("|coef| LR (C=0.001)")
    ax.set_title(f"T23.2 · Pearson |coef|↔|t| = {stats['pearson_abs']:.4f} · Spearman = {stats['spearman_abs']:.4f}")
    ax.legend(fontsize=8)
    ps.save(fig, out_dir / "hinh2_scatter_coef_t.png")

    # Hinh 3: phu thuoc trong so va AUC vao muc phat L2
    fig, (ax3, ax4) = plt.subplots(1, 2, figsize=(9, 3.4))
    Cs = [s_["C"] for s_ in sweep]
    ax3.plot(Cs, [s_["max_abs_coef"] for s_ in sweep], marker="o", ms=4, color=ps.BLUE, label="max |coef|")
    ax3.plot(Cs, [s_["l2_norm"] / 10 for s_ in sweep], marker="s", ms=4, color=ps.ORANGE, label="‖coef‖₂ / 10")
    ax3.set_xscale("log")
    ax3.set_xlabel("C (nghịch đảo của phạt L2)")
    ax3.set_ylabel("Độ lớn trọng số")
    ax3.legend(fontsize=8)
    ax4.plot(Cs, [s_["val_auc"] for s_ in sweep], marker="o", ms=4, color=ps.AQUA)
    ax4.set_xscale("log")
    ax4.set_xlabel("C (nghịch đảo của phạt L2)")
    ax4.set_ylabel("ROC-AUC validation")
    ax3.set_title("T23.2 · Trọng số và AUC theo mức phạt L2")
    ps.save(fig, out_dir / "hinh3_phu_thuoc_l2.png")

    stats["started_at"] = started
    stats["finished_at"] = now()
    stats["command"] = f"python -m src.qc.compare_weights_t {cfg_path} {npz_path} {out_dir}"
    stats["config_sha256"] = cfg_sha
    stats["final_test_read"] = False
    stats["environment"] = env()
    write_json(out_dir / "coef_t_stats.json", stats)
    for k, v in stats.items():
        print(k, ":", v)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
