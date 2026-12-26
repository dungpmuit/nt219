#!/usr/bin/env python3
"""Tính t, Holm, bảng và hình SR-04 từ partial.npz do run_sr04 tạo.

Dùng:  python -m src.baselines.sr04_report configs/sr04.json partial.npz experiments/logs/sr04
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats

from src.baselines.welch import holm
from src.plotstyle import BLUE, MUTED, ORANGE, plt, save
from src.runlog import env, now, write_csv, write_json


def main(cfg_path, part, out):
    out = Path(out)
    raw = Path(cfg_path).read_bytes()
    cfg, cfg_sha = json.loads(raw), hashlib.sha256(raw).hexdigest()
    z = np.load(part)
    if str(z["cfg"]) != cfg_sha or int(z["done"]) != cfg["traces"][1] - cfg["traces"][0]:
        raise SystemExit("partial.npz chưa chạy xong hoặc khác config")
    n = cfg["budget_per_group"]
    mean = z["S"][0] / n
    v = (z["S"][1] / n - mean ** 2) / (n - 1)  # phương sai không chệch chia cho n
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.nan_to_num((mean[1] - mean[0]) / np.sqrt(v.sum(0)))
        df = np.nan_to_num(v.sum(0) ** 2 / (v ** 2).sum(0) * (n - 1), nan=1.0)
    p = 2 * stats.t.sf(np.abs(t), df)
    rows = []
    for b in range(16):
        sig, adj = holm(p[b], cfg["alpha"])
        k = int(np.abs(t[b]).argmax())
        rows.append([b, "không mask" if b in cfg["arms"]["khong_mask"] else "có mask", n, round(float(abs(t[b][k])), 3), k,
                     float(f"{adj.min():.3e}"), int(sig.sum()), int((np.abs(t[b]) > cfg["tvla_reference_t"]).sum())])
    write_csv(out / "sr04_theo_byte.csv", ["byte", "nhanh", "trace_moi_nhom", "max_abs_t", "mau_raw", "p_holm_nho_nhat", "diem_holm", "diem_vuot_4_5"], rows)
    write_json(out / "sr04_log.json", {"run_id": cfg["id"], "analysed_at": now(), "config": str(cfg_path), "config_sha256": cfg_sha,
               "partial_sha256": hashlib.sha256(Path(part).read_bytes()).hexdigest(), "traces": cfg["traces"], "window": cfg["window"],
               "final_test_read": False, "rows": rows, "environment": env()})

    fig, ax = plt.subplots(3, 1, figsize=(7.2, 6), sharex=True, sharey=True)
    q = 50
    x = np.arange(0, t.shape[1], q)
    for a, b, c in zip(ax, (0, 1, 2), (BLUE, BLUE, ORANGE)):
        s = t[b].reshape(-1, q)
        a.vlines(x, s.min(1), s.max(1), color=c, lw=0.7)
        for h in (-1, 1):
            a.axhline(h * cfg["tvla_reference_t"], color=MUTED, lw=0.8, ls="--")
        a.set(title=f"Byte {b}, {'mask bằng 0 (không bảo vệ)' if b < 2 else 'có mask'}", ylabel="t (B − A)", xlim=(0, t.shape[1]))
    ax[2].set_xlabel("Mẫu trong trace gốc 100.000 điểm (mỗi vạch là min–max của 50 mẫu)")
    save(fig, out / "hinh1_t_byte_0_1_2.png")

    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    ax.bar(range(16), [r[3] for r in rows], color=[BLUE if r[0] < 2 else ORANGE for r in rows], width=0.7)
    ax.axhline(cfg["tvla_reference_t"], color=MUTED, lw=0.8, ls="--")
    ax.set(xticks=range(16), xlabel="Byte trạng thái", ylabel="max |t|", title="max |t| trên 100.000 mẫu, 24.000 trace mỗi nhóm")
    ax.grid(axis="x", visible=False)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c, label=l) for c, l in ((BLUE, "Không mask"), (ORANGE, "Có mask"))])
    save(fig, out / "hinh2_max_t_theo_byte.png")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
