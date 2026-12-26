#!/usr/bin/env python3
"""T19.2: kiểm tra pipeline tiền xử lý trên development.

Dùng:  python -m src.qc.check_pipeline configs/ml_v1.json experiments/logs/t19.2-pipeline.json
"""
import json
import sys

import h5py
import numpy as np

import src.preprocessing.pipeline as P
from src.data.dev import N_DEV, ROOT, check_inputs, load_config
from src.runlog import env, now, write_json
from src.train import load_split


def main(cfg_path, out):
    started = now()
    cfg, cfg_sha = load_config(cfg_path)
    check_inputs(cfg)
    for v in cfg["desync"].values():
        check_inputs({**cfg, **v})
    d = load_split(cfg)
    A, B = d["X"][d["tr"]], d["X"][d["va"]]
    checks = []

    def add(name, ok, value):
        checks.append({"check": name, "pass": bool(ok), "value": value})
        print("PASS" if ok else "FAIL", name, value, flush=True)

    pipe = P.Pipeline(["zscore"])
    Za = pipe.fit_transform(A)
    h = pipe.sha256()
    dev = float(max(np.abs(Za.mean(0, dtype=np.float64)).max(), np.abs(Za.std(0, dtype=np.float64) - 1).max()))
    add("z-score: train có trung bình 0, độ lệch chuẩn 1 tại mọi mẫu", dev < 1e-3, dev)
    m, s = A.mean(0), A.std(0)  # float64, tính độc lập với pipeline
    err = float(np.abs(pipe.transform(B) - (B - m) / s).max())
    add("z-score: validation dùng đúng tham số của train", err < 1e-3, err)
    pipe.transform(np.zeros_like(B))
    add("Thay toàn bộ validation không đổi SHA-256 tham số", pipe.sha256() == h, h)
    p2 = P.Pipeline(["zscore"])
    p2.fit_transform(A)
    add("Khớp lại trên train ra đúng SHA-256", p2.sha256() == h, p2.sha256())
    p3 = P.Pipeline(["zscore"])
    p3.fit_transform(np.concatenate([A, B]))
    add("Đối chứng: khớp cả train và validation phải ra SHA-256 khác", p3.sha256() != h, p3.sha256())

    want = {"raw": 700, "zscore": 700, "cua_so_450_620": 170, "lam_muot_5": 696, "giam_mau_2": 350, "giam_mau_5": 140, "chuan_hoa_tung_trace": 700}
    for k, steps in cfg["ablation"].items():
        p = P.Pipeline(steps)
        a, b = p.fit_transform(A[:5000]), p.transform(B[:500])
        ok = a.shape == (5000, want[k]) and b.shape == (500, want[k]) and np.isfinite(a).all() and np.isfinite(b).all() and a.dtype == np.float32
        add(f"Kích thước và giá trị hữu hạn: {k}", ok, a.shape[1])
    x = np.arange(20, dtype=np.int8)[None]
    add("Làm mượt 5 mẫu trên dãy 0..19", np.allclose(P.Pipeline(["smooth_5"]).fit_transform(x)[0], np.arange(2, 18)), "2..17")
    add("Giảm mẫu 5 lần trên dãy 0..19", np.allclose(P.Pipeline(["mean_pool_5"]).fit_transform(x)[0], [2, 7, 12, 17]), "2, 7, 12, 17")

    # Căn chỉnh: chạy trên một trục chỉ số để biết pipeline dịch từng trace bao nhiêu, so với trường desync
    for D, v in cfg["desync"].items():
        with h5py.File(ROOT / v["dataset"], "r") as f:
            g = f["Profiling_traces"]
            Y, true = g["traces"][:], g["metadata"]["desync"][:].ravel().astype(int)
        assert len(Y) == N_DEV
        p = P.Pipeline([f"align_{D}"])
        p.fit_transform(Y[d["tr"]])
        shift = np.concatenate([P.lags(Y[i:i + 5000].astype(np.float32), p.params[0][0], int(D)) for i in range(0, N_DEV, 5000)])
        off = shift + true
        off = off - int(np.median(off))
        c = {int(k): int(n) for k, n in zip(*np.unique(off, return_counts=True))}
        add(f"Căn chỉnh D = {D}: độ dịch tìm được khớp trường desync, sai tối đa 1 mẫu, 50.000 trace", np.abs(off).max() <= 1, c)
        add(f"Miền desync D = {D}", true.min() == 0 and true.max() == int(D) - 1, [int(true.min()), int(true.max())])
    ok = all(c["pass"] for c in checks)
    write_json(out, {"task": "T19.2", "started_at": started, "finished_at": now(), "command": f"python -m src.qc.check_pipeline {cfg_path} {out}",
                     "config_sha256": cfg_sha, "final_test_read": False, "passed": sum(c["pass"] for c in checks), "total": len(checks), "checks": checks, "environment": env()})
    print("TONG:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:]))
