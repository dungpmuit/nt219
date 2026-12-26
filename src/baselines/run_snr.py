#!/usr/bin/env python3
"""SNR theo giá trị byte cho snr1..snr5 của bài báo ASCAD, trên train.

Dùng:  python -m src.baselines.run_snr configs/e1.json experiments/logs/e1
"""
import sys
from pathlib import Path

import h5py
import numpy as np

from src.baselines.run_sr04 import aes_sbox
from src.data.dev import N_DEV, check_inputs, load_config, load_dev
from src.plotstyle import AQUA, BLUE, MUTED, ORANGE, plt, save
from src.runlog import write_csv


def snr(X, v):
    n = np.bincount(v, minlength=256)
    m = np.stack([X[v == c].mean(0) for c in range(256)])
    s = np.stack([X[v == c].var(0) for c in range(256)])
    w = (n / n.sum())[:, None]
    return (w * (m - X.mean(0)) ** 2).sum(0) / (w * s).sum(0)


def main(cfg_path, out):
    cfg, _ = load_config(cfg_path)
    check_inputs(cfg)
    d = load_dev(cfg)
    tr = d["split"] == "train"
    X = d["X"][tr].astype(np.float32)
    with h5py.File(cfg["dataset"], "r") as f:
        m = f["Profiling_traces/metadata"][:N_DEV][tr]
    s, r3, ro = aes_sbox()[m["plaintext"][:, 2] ^ m["key"][:, 2]], m["masks"][:, 0], m["masks"][:, 15]
    V = {"snr1 sbox": s, "snr2 sbox^r_out": s ^ ro, "snr3 r_out": ro, "snr4 sbox^r[3]": s ^ r3, "snr5 r[3]": r3,
         "xao_nhan": np.random.default_rng(cfg["seed"]).permutation(s)}
    R = {k: snr(X, v) for k, v in V.items()}
    write_csv(Path(out) / "snr_tung_mau.csv", ["mau", *R], [[i, *(f"{R[k][i]:.6f}" for k in R)] for i in range(X.shape[1])])
    write_csv(Path(out) / "snr_dinh.csv", ["gia_tri", "snr_lon_nhat", "mau"], [[k, f"{v.max():.4f}", int(v.argmax())] for k, v in R.items()])
    fig, ax = plt.subplots(2, 1, figsize=(7.2, 4.6), sharex=True)
    for k, c, ls in (("snr2 sbox^r_out", BLUE, "-"), ("snr3 r_out", ORANGE, "--"), ("snr1 sbox", MUTED, ":")):
        ax[0].plot(R[k], color=c, ls=ls, lw=1.2, label=k)
    for k, c, ls in (("snr4 sbox^r[3]", BLUE, "-"), ("snr5 r[3]", ORANGE, "--"), ("snr1 sbox", MUTED, ":")):
        ax[1].plot(R[k], color=c, ls=ls, lw=1.2, label=k)
    ax[0].set(title="Cặp share dùng r_out", ylabel="SNR", xlim=(0, 699))
    ax[1].set(title="Cặp share dùng r[3]", ylabel="SNR", xlabel="Mẫu trong ROI")
    for a in ax:
        a.legend(fontsize=8, loc="upper center", ncol=3)
        a.set_ylim(0, a.get_ylim()[1] * 1.2)
    save(fig, Path(out) / "hinh5_snr.png")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
