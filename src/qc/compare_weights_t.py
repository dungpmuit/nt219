"""T23.2: So sánh trọng số LR với đường t G1.

Dùng:
    python -m src.qc.compare_weights_t experiments/logs/ml/checkpoints/logreg_seed0.npz \
        experiments/logs/e1/e1_tung_mau.csv \
        report/T23.2
"""
import sys
from pathlib import Path

import numpy as np

# -- matplotlib cần import trước plotstyle
import src.plotstyle as ps  # noqa: F401 — sets rcParams
import matplotlib.pyplot as plt

from scipy.stats import pearsonr, spearmanr


def load_data(npz_path: Path, csv_path: Path):
    d = np.load(npz_path)
    coef = d["coef"].astype(np.float64)  # shape (700,)

    import csv
    rows = list(csv.DictReader(csv_path.open(encoding="utf-8")))
    t = np.array([float(r["t_G1"]) for r in rows])
    holm = np.array([int(r["dat_holm_G1"]) for r in rows], dtype=bool)
    return coef, t, holm


def holm_regions(holm: np.ndarray):
    """Trả về danh sách (start, end) của các đoạn liên tiếp đạt Holm."""
    regions = []
    in_region = False
    start = 0
    for i, v in enumerate(holm):
        if v and not in_region:
            start = i
            in_region = True
        elif not v and in_region:
            regions.append((start, i - 1))
            in_region = False
    if in_region:
        regions.append((start, len(holm) - 1))
    return regions


def plot_comparison(coef, t, holm, out_dir: Path):
    """Hình 1: trọng số LR và đường t G1 cạnh nhau theo mẫu."""
    fig, (ax_top, ax_bot) = plt.subplots(2, 1, figsize=(9, 5), sharex=True)
    x = np.arange(len(coef))

    # --- panel trên: đường t ---
    ax_top.plot(x, t, color=ps.BLUE, lw=0.9, label="|t| Welch G1")
    regions = holm_regions(holm)
    first = True
    for s, e in regions:
        ax_top.axvspan(s, e, color=ps.ORANGE, alpha=0.25,
                       label="Đạt Holm" if first else None)
        first = False
    ax_top.axhline(0, color=ps.MUTED, lw=0.5, ls="--")
    ax_top.set_ylabel("Thống kê t (G1)")
    ax_top.legend(fontsize=8)

    # --- panel dưới: trọng số LR ---
    pos_mask = coef >= 0
    ax_bot.bar(x[pos_mask], coef[pos_mask], color=ps.BLUE, width=1.0,
               alpha=0.8, label="coef > 0")
    ax_bot.bar(x[~pos_mask], coef[~pos_mask], color=ps.ORANGE, width=1.0,
               alpha=0.8, label="coef < 0")
    for s, e in regions:
        ax_bot.axvspan(s, e, color=ps.ORANGE, alpha=0.15)
    ax_bot.axhline(0, color=ps.MUTED, lw=0.5, ls="--")
    ax_bot.set_xlabel("Chỉ số mẫu (0–699)")
    ax_bot.set_ylabel("Trọng số LR (C=0.001)")
    ax_bot.legend(fontsize=8)

    ax_top.set_title("T23.2 · Trọng số Logistic Regression so với đường t G1 (ASCAD fixed key)")

    out_path = out_dir / "hinh1_coef_vs_t.png"
    ps.save(fig, out_path)
    return out_path


def plot_scatter(coef, t, out_dir: Path):
    """Hình 2: scatter |coef| vs |t|."""
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.scatter(np.abs(t), np.abs(coef), s=4, alpha=0.4, color=ps.BLUE,
               rasterized=True)

    # highlight top 10 |coef|
    top10 = np.argsort(np.abs(coef))[-10:]
    ax.scatter(np.abs(t[top10]), np.abs(coef[top10]), s=18, color=ps.ORANGE,
               label="Top 10 |coef|", zorder=5)
    for i in top10:
        ax.annotate(str(i), (np.abs(t[i]), np.abs(coef[i])),
                    textcoords="offset points", xytext=(3, 2), fontsize=6)

    pr, _ = pearsonr(np.abs(coef), np.abs(t))
    sp = spearmanr(np.abs(coef), np.abs(t)).statistic
    ax.set_xlabel("|t| Welch G1")
    ax.set_ylabel("|coef| LR (C=0.001)")
    ax.set_title(f"T23.2 · Tương quan |coef|↔|t|  Pearson={pr:.4f}  Spearman={sp:.4f}")
    ax.legend(fontsize=8)

    out_path = out_dir / "hinh2_scatter_coef_t.png"
    ps.save(fig, out_path)
    return out_path


def compute_stats(coef, t, holm):
    pr, _ = pearsonr(coef, t)
    pr_abs, _ = pearsonr(np.abs(coef), np.abs(t))
    sp = spearmanr(np.abs(coef), np.abs(t)).statistic

    # Tương quan mẫu kề nhau
    lag1_coef = np.corrcoef(coef[:-1], coef[1:])[0, 1]
    lag1_t = np.corrcoef(t[:-1], t[1:])[0, 1]

    regions = holm_regions(holm)
    top10_idx = np.argsort(np.abs(coef))[-10:][::-1].tolist()

    # Tỷ lệ |coef| trung bình trong vùng Holm vs ngoài
    mean_in = float(np.abs(coef[holm]).mean())
    mean_out = float(np.abs(coef[~holm]).mean())

    return {
        "pearson_coef_vs_t": round(float(pr), 4),
        "pearson_abs_coef_vs_abs_t": round(float(pr_abs), 4),
        "spearman_abs_coef_vs_abs_t": round(float(sp), 4),
        "lag1_autocorr_coef": round(float(lag1_coef), 4),
        "lag1_autocorr_t": round(float(lag1_t), 4),
        "mean_abs_coef_in_holm": round(mean_in, 6),
        "mean_abs_coef_out_holm": round(mean_out, 6),
        "ratio_in_vs_out": round(mean_in / mean_out, 2),
        "n_holm_samples": int(holm.sum()),
        "n_holm_regions": len(regions),
        "holm_regions": [list(r) for r in regions],
        "top10_abs_coef_idx": top10_idx,
        "coef_max": round(float(coef.max()), 6),
        "coef_min": round(float(coef.min()), 6),
        "coef_max_abs": round(float(np.abs(coef).max()), 6),
    }


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(1)

    npz_path = Path(sys.argv[1])
    csv_path = Path(sys.argv[2])
    out_dir = Path(sys.argv[3])
    out_dir.mkdir(parents=True, exist_ok=True)

    coef, t, holm = load_data(npz_path, csv_path)
    stats = compute_stats(coef, t, holm)

    p1 = plot_comparison(coef, t, holm, out_dir)
    p2 = plot_scatter(coef, t, out_dir)

    import json
    stats_path = out_dir / "coef_t_stats.json"
    stats_path.write_text(json.dumps(stats, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("Figures:", p1, p2)
    print("Stats:", stats_path)
    for k, v in stats.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
