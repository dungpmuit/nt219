#!/usr/bin/env python3
"""QC độc lập trên 50.000 trace development, dùng để duyệt chéo T14.1 và T14.2.

Dùng:  python -m src.qc.qc_dev configs/e1.json report/T14-duyet-cheo
Quy tắc loại trace (đặt trước khi chạy): sai shape/dtype, có NaN/Inf, trace hằng, hoặc có hơn 1% mẫu
chạm biên int8 (-128, 127). Biên độ lạ và độ lệch thời gian chỉ được ghi nhận, không tự loại.
"""
import sys
from pathlib import Path

import h5py  # noqa: F401  (ghi phiên bản vào log)
import numpy as np
from scipy import stats

from src.baselines.welch import holm, welch
from src.data.dev import check_inputs, load_config, load_dev
from src.plotstyle import AQUA, BLUE, MUTED, ORANGE, plt, save
from src.runlog import env, now, write_csv, write_json

MAX_LAG = 20
BLOCK = 1000


def main(cfg_path, out):
    out = Path(out)
    started = now()
    cfg, cfg_sha = load_config(cfg_path)
    check_inputs(cfg)
    d = load_dev(cfg)
    X, F = d["X"], d["X"].astype(np.float32)
    lo, hi = X.min(1), X.max(1)
    clip = ((X == -128) | (X == 127)).sum(1)
    constant = lo == hi
    excluded = constant | (clip > 0.01 * X.shape[1]) | ~np.isfinite(F).all(1)

    # Độ lệch thời gian: lag cho tương quan lớn nhất với trace trung bình của train
    ref = F[d["split"] == "train"].mean(0)
    core = slice(MAX_LAG, X.shape[1] - MAX_LAG)
    Z = F[:, core] - F[:, core].mean(1, keepdims=True)
    Z /= np.linalg.norm(Z, axis=1, keepdims=True)
    lags = np.arange(-MAX_LAG, MAX_LAG + 1)
    T = np.stack([np.roll(ref, k)[core] for k in lags], 1)
    T = (T - T.mean(0)) / np.linalg.norm(T - T.mean(0), axis=0)
    corr = Z @ T
    lag, best, at0 = lags[corr.argmax(1)], corr.max(1), corr[:, MAX_LAG]

    rows = []
    for s in ("train", "val"):
        for name, c in (("A", 0), ("B", 1), ("A+B", None)):
            m = (d["split"] == s) & ((d["g1"] == c) if c is not None else True)
            v = F[m]
            rows.append([s, name, int(m.sum()), int((m & excluded).sum()), int((m & ~excluded).sum()),
                         X.shape[1], str(X.dtype), int(X[m].min()), int(X[m].max()), int(clip[m].sum()),
                         round(float(v.mean()), 4), round(float(v.std()), 4),
                         int((lag[m] != 0).sum()), round(float(at0[m].mean()), 4), round(float(at0[m].min()), 4)])
    write_csv(out / "qc_theo_tap_va_nhom.csv",
              ["tap", "nhom", "truoc_qc", "bi_loai", "sau_qc", "so_mau", "dtype", "min", "max", "mau_cham_bien_int8",
               "trung_binh", "do_lech_chuan", "trace_co_lag_khac_0", "tuong_quan_tb", "tuong_quan_min"], rows)

    # Theo khối 1.000 chỉ số
    nb = len(X) // BLOCK
    tm, ts = X.mean(1), X.std(1)  # float64
    B = lambda v: v.reshape(nb, BLOCK)
    blocks = [[i, i * BLOCK, (i + 1) * BLOCK - 1, round(float(B(tm)[i].mean()), 4), round(float(B(ts)[i].mean()), 4),
               round(float(B(at0)[i].mean()), 5), int((B(lag)[i] != 0).sum()), int(B(d["g1"])[i].sum())] for i in range(nb)]
    write_csv(out / "qc_theo_khoi.csv", ["khoi", "tu", "den", "muc_trung_binh", "do_lech_chuan", "tuong_quan_tb",
                                         "trace_co_lag_khac_0", "so_B"], blocks)
    anova = {k: [float(x) for x in stats.f_oneway(*B(v))] for k, v in (("muc_trung_binh", tm), ("do_lech_chuan", ts))}
    rho = {k: [float(x) for x in stats.spearmanr(np.arange(nb), B(v).mean(1))] for k, v in (("muc_trung_binh", tm), ("do_lech_chuan", ts))}
    half = (d["index"] >= len(X) // 2).astype(int)
    t_half, _, p_half = welch(F, half)
    n_half = int(holm(p_half, 0.05)[0].sum())
    dup = len(X) - len(np.unique(X, axis=0))
    g1_block = stats.chi2_contingency(np.stack([B(d["g1"]).sum(1), BLOCK - B(d["g1"]).sum(1)]))[:2]

    write_csv(out / "trace_bi_loai.csv", ["trace_id", "ly_do"], [[t, "vi phạm quy tắc QC"] for t in d["trace_id"][excluded]])
    write_json(out / "qc_log.json", {
        "task": "Duyệt chéo T14", "started_at": started, "config": str(cfg_path), "config_sha256": cfg_sha,
        "command": f"python -m src.qc.qc_dev {cfg_path} {out}", "traces": len(X), "excluded": int(excluded.sum()),
        "range": [int(X.min()), int(X.max())], "samples_at_int8_limit": int(clip.sum()), "constant_traces": int(constant.sum()),
        "duplicate_traces": int(dup), "lag_counts": {int(k): int(v) for k, v in zip(*np.unique(lag, return_counts=True))},
        "corr_with_mean": {"mean": float(at0.mean()), "p01": float(np.quantile(at0, .01)), "min": float(at0.min())},
        "index_blocks": {"size": BLOCK, "anova_F_p": anova, "spearman_rho_p": rho,
                         "mean_level_range": [min(b[3] for b in blocks), max(b[3] for b in blocks)]},
        "first_vs_second_half_by_index": {"max_abs_t": float(np.abs(t_half).max()), "holm_points": n_half},
        "label_balance_by_block_chi2_p": [float(x) for x in g1_block], "environment": env()})

    fig, ax = plt.subplots(2, 1, figsize=(7.2, 5), sharex=True)
    x = np.arange(X.shape[1])
    for k, c in zip((0, 10_000, 40_000), (BLUE, ORANGE, AQUA)):
        ax[0].plot(x, X[k], color=c, lw=0.8, label=d["trace_id"][k])
    ax[0].set(ylabel="Biên độ (int8)", title="Ba trace mẫu")
    ax[0].legend(ncol=3, loc="lower right", bbox_to_anchor=(1, 1), fontsize=8)
    mu, sd = F.mean(0), F.std(0)
    ax[1].fill_between(x, mu - sd, mu + sd, color=BLUE, alpha=0.2, lw=0, label="±1 độ lệch chuẩn")
    ax[1].plot(x, mu, color=BLUE, label="Trung bình 50.000 trace")
    ax[1].set(xlabel="Mẫu trong ROI (0 ứng với mẫu 45.400 của trace gốc)", ylabel="Biên độ (int8)", title="Trung bình và độ phân tán", xlim=(0, 699))
    ax[1].legend(ncol=2, loc="lower right", bbox_to_anchor=(1, 1), fontsize=8)
    save(fig, out / "hinh1_trace_mau.png")

    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.9))
    bins = np.arange(X.min(), X.max() + 2) - 0.5
    for s, c, st in (("train", BLUE, "-"), ("val", ORANGE, "--")):
        h, _ = np.histogram(X[d["split"] == s], bins=bins, density=True)
        ax[0].plot(bins[:-1] + 0.5, h, color=c, ls=st, label=s)
    ax[0].set(xlabel="Biên độ (int8)", ylabel="Mật độ", title="Phân bố biên độ theo tập")
    ax[0].legend()
    for c, n, col, st in ((0, "A", BLUE, "-"), (1, "B", ORANGE, "--")):
        h, _ = np.histogram(X[d["g1"] == c], bins=bins, density=True)
        ax[1].plot(bins[:-1] + 0.5, h, color=col, ls=st, label=n)
    ax[1].set(xlabel="Biên độ (int8)", title="Phân bố biên độ theo nhóm G1")
    ax[1].legend()
    save(fig, out / "hinh2_phan_bo.png")

    fig, ax = plt.subplots(2, 1, figsize=(7.2, 4.2), sharex=True)
    xb = np.arange(nb)
    for a, v, lab in ((ax[0], tm, "Mức trung bình"), (ax[1], ts, "Độ lệch chuẩn")):
        m, se = B(v).mean(1), B(v).std(1, ddof=1) / np.sqrt(BLOCK)
        a.errorbar(xb, m, yerr=1.96 * se, color=BLUE, marker="o", ms=3, lw=1, elinewidth=0.8)
        a.axhline(v.mean(), color=MUTED, lw=0.8, ls="--")
        a.set_ylabel(lab)
    ax[0].set_title("Thống kê từng trace theo khối 1.000 chỉ số, khoảng tin cậy 95%")
    ax[1].set_xlabel("Khối chỉ số trace")
    save(fig, out / "hinh3_theo_khoi.png")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
