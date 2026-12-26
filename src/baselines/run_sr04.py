#!/usr/bin/env python3
"""SR-04: rò rỉ bậc 1 của S-box ở byte không mask (0, 1) và byte có mask (2..15) trên cùng trace raw.

Dùng:  python -m src.baselines.run_sr04 configs/sr04.json THU_MUC [--limit-seconds N]
Đọc file raw theo khối và lưu tổng tạm vào THU_MUC/partial.npz, nên có thể dừng rồi chạy tiếp.
Chỉ đọc trace 0..49999 (development).
"""
import argparse
import hashlib
import json
import time
from pathlib import Path

import h5py
import numpy as np

BLOCK = 1000


def aes_sbox():
    p = q = 1
    s = [0x63] * 256
    while True:
        p = p ^ ((p << 1) & 0xFF) ^ (0x1B if p & 0x80 else 0)
        q ^= q << 1
        q ^= q << 2
        q ^= q << 4
        q &= 0xFF
        if q & 0x80:
            q ^= 0x09
        x = q ^ (((q << 1) | (q >> 7)) & 0xFF) ^ (((q << 2) | (q >> 6)) & 0xFF) ^ (((q << 3) | (q >> 5)) & 0xFF) ^ (((q << 4) | (q >> 4)) & 0xFF)
        s[p] = x ^ 0x63
        if p == 1:
            return np.array(s, np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--limit-seconds", type=float, default=float("inf"))
    a = ap.parse_args()
    raw_cfg = a.config.read_bytes()
    cfg, cfg_sha = json.loads(raw_cfg), hashlib.sha256(raw_cfg).hexdigest()
    a.out.mkdir(parents=True, exist_ok=True)
    t0, (lo, hi) = time.time(), cfg["traces"]
    with h5py.File(cfg["dataset"], "r") as f:
        meta = f["metadata"][:]
        if hashlib.sha256(meta.tobytes()).hexdigest() != cfg["dataset_metadata_sha256"]:
            raise SystemExit("metadata của file raw sai SHA-256")
        y = aes_sbox()[meta["plaintext"][lo:hi] ^ meta["key"][lo:hi]] & 1  # (n, 16)
        rng = np.random.default_rng(cfg["seed"])
        W = np.zeros((2, 16, hi - lo), np.float32)
        for b in range(16):
            for c in (0, 1):
                W[c, b, rng.permutation(np.where(y[:, b] == c)[0])[:cfg["budget_per_group"]]] = 1
        assert (W.sum(2) == cfg["budget_per_group"]).all()
        part, m = a.out / "partial.npz", cfg["window"][1]
        S, done = np.zeros((2, 2, 16, m)), 0
        if part.exists():
            z = np.load(part)
            S, done = z["S"], int(z["done"])
            assert str(z["cfg"]) == cfg_sha
        while done < hi - lo and time.time() - t0 < a.limit_seconds:
            X = f["traces"][lo + done:lo + done + BLOCK].astype(np.float32)
            w = W[:, :, done:done + BLOCK].reshape(32, -1)
            S[0] += (w @ X).reshape(2, 16, m)
            S[1] += (w @ np.square(X, out=X)).reshape(2, 16, m)
            done += BLOCK
        np.savez(part, S=S, done=done, cfg=cfg_sha)
    print(f"{done}/{hi - lo} trace, {time.time() - t0:.0f} giây")


if __name__ == "__main__":
    main()
