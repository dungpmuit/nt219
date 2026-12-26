#!/usr/bin/env python3
"""Phân tích thêm sau khi có kết quả SR-04 (không nằm trong config đã khóa): vì sao byte 5 vượt tiêu chí.

Dùng:  python -m src.baselines.explore_byte5 extract data/raw/ATMega8515_raw_traces.h5 w5.npz
       python -m src.baselines.explore_byte5 analyse w5.npz data/raw/ASCAD.h5 experiments/logs/sr04
"""
import sys
from pathlib import Path

import h5py
import numpy as np

from src.baselines.run_sr04 import aes_sbox

LO, HI, N, BYTE = 41_500, 42_300, 50_000, 5


def extract(raw, out):
    with h5py.File(raw, "r") as f:
        np.savez_compressed(out, X=np.concatenate([f["traces"][i:i + 5000, LO:HI] for i in range(0, N, 5000)]))


def analyse(npz, ascad, out):
    from src.baselines.welch import welch
    from src.runlog import write_csv
    X = np.load(npz)["X"].astype(np.float32)
    with h5py.File(ascad, "r") as f:
        m = f["Profiling_traces/metadata"][:]
    p, k, r, r_in, r_out = m["plaintext"][:, BYTE], m["key"][:, BYTE], m["masks"][:, BYTE - 2], m["masks"][:, 14], m["masks"][:, 15]
    s = aes_sbox()[p ^ k]
    half = np.arange(len(X)) % 2
    rows = []
    for b in range(8):
        y = (s >> b) & 1
        t = welch(X, y)[0]
        i = int(np.abs(t).argmax())
        rows.append([b, LO + i, round(float(t[i]), 2)] + [round(float(welch(X[half == h, i:i + 1], y[half == h])[0][0]), 2) for h in (0, 1)])
    write_csv(Path(out) / "sr04_byte5_tung_bit.csv", ["bit_sbox_chua_mask", "mau_raw", "t_tat_ca", "t_nua_chan", "t_nua_le"], rows)
    Z = (X - X.mean(0)) / X.std(0)
    rows = []
    for name, v in (("sbox(p^k)", s), ("sbox(p^k)^r_out", s ^ r_out), ("sbox(p^k)^r[5]", s ^ r), ("r[5]", r), ("p", p), ("p^k", p ^ k), ("p^k^r_in", p ^ k ^ r_in)):
        hw = np.unpackbits(v[:, None], axis=1).sum(1).astype(np.float32)
        c = Z.T @ ((hw - hw.mean()) / hw.std()) / len(hw)
        i = int(np.abs(c).argmax())
        rows.append([name, LO + i, round(float(c[i]), 4)])
    write_csv(Path(out) / "sr04_byte5_tuong_quan.csv", ["gia_tri", "mau_raw", "tuong_quan_HW"], rows)


if __name__ == "__main__":
    {"extract": extract, "analyse": analyse}[sys.argv[1]](*sys.argv[2:])
