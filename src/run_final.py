#!/usr/bin/env python3
"""T33.2, T34, T36: đánh giá cuối bằng các mô hình đã đóng băng ở T32.1.

Dùng:  python -m src.run_final val OUT    (chạy thử trên validation, phải ra đúng số đã ghi trong log)
       python -m src.run_final test OUT   (đọc Attack_traces, chạy một lần)
Không chọn mô hình, ngưỡng hay tiền xử lý ở đây. Ngưỡng lấy từ log development theo từng seed.
"""
import csv
import json
import subprocess
import sys
from pathlib import Path

import h5py
import numpy as np
import torch

from src.baselines.welch import balanced
from src.data.dev import ROOT, check_inputs, load_config, sha256
from src.evaluate import bootstrap, ci, fast_auc, metrics
from src.models import nets
from src.plotstyle import AQUA, BLUE, MUTED, ORANGE, YELLOW, plt, save
from src.preprocessing.pipeline import Pipeline
from src.runlog import env, now, write_csv, write_json
from src.train import _torch_scores, fit, load_split

MODELS = {"logreg": ("ml", "configs/ml.json"), "rf": ("ml", "configs/ml.json"),
          "mlp": ("ml", "configs/ml.json"), "cnn_head": ("e3", "configs/ml_v2.json")}
NAMES = {"logreg": "Logistic Regression", "rf": "Random Forest", "mlp": "MLP nông", "cnn_head": "1D-CNN E3"}
LOGS = ROOT / "experiments/logs"


def load_frozen(d, Xtr):
    """Nạp 4 mô hình đã khóa. Trả về {(tên, seed): (hàm chấm điểm, ngưỡng, ROC-AUC validation trong log)}."""
    M = {}
    for name, (folder, cfg_path) in MODELS.items():
        cfg, cfg_sha = load_config(ROOT / cfg_path)
        j = json.loads((LOGS / folder / f"{name}.json").read_text(encoding="utf-8"))
        assert j["config_sha256"] == cfg_sha, f"{name}: config khác với lúc huấn luyện"
        for r in j["seeds"]:
            seed = r["seed"]
            if name == "rf":  # RF không lưu checkpoint: huấn luyện lại với seed và cấu hình đã khóa
                score = fit(name, r["params"], cfg, Xtr, d["g1"][d["tr"]], Xtr[:8], d["g1"][d["tr"]][:8], seed)[0]
            else:
                p = LOGS / folder / "checkpoints" / r["checkpoint"]
                assert sha256(p) == r["checkpoint_sha256"], f"{p} sai SHA-256"
                if name == "logreg":
                    z = dict(np.load(p))
                    score = lambda X, z=z: X @ z["coef"] + z["intercept"]
                else:
                    net = getattr(nets, name)(700, r["params"].get("hidden") or r["params"]["filters"], cfg["neural"]["dropout"])
                    net.load_state_dict(torch.load(p))
                    score = lambda X, n=net: _torch_scores(n, X)
            M[name, seed] = (score, r["val"]["threshold"], r["val"]["roc_auc"])
    return M


def eval_set(mode, cfg, d):
    """Chỉ số trong manifest, nhãn và trace của tập đánh giá (gốc, desync 50, desync 100)."""
    with open(ROOT / cfg["manifest"], newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if mode == "val":
        idx, group = d["va"], "Profiling_traces"
    else:
        pool = np.array([i for i, r in enumerate(rows) if r["split"] == "final_test"])
        assert len(pool) == 10_000 and all(rows[i]["qc_flag"] == "ok" for i in pool)
        y_all = np.array([int(rows[i]["group_g1"]) for i in pool])
        idx = pool[balanced(y_all, np.zeros(len(pool), int), np.random.default_rng(cfg["budget_seed"]))]
        group = "Attack_traces"
    assert all(rows[i]["source_group"] == group for i in idx)
    src = np.array([int(rows[i]["source_index"]) for i in idx])
    X, meta = {}, None
    for D, c in ((0, cfg), (50, cfg["desync"]["50"]), (100, cfg["desync"]["100"])):
        assert sha256(ROOT / c["dataset"]) == c["dataset_sha256"]
        with h5py.File(ROOT / c["dataset"], "r") as f:
            X[D] = f[f"{group}/traces"][:][src]
            m = f[f"{group}/metadata"][:][src]
        m = np.stack([m["plaintext"], m["key"], m["masks"]])
        assert meta is None or (m == meta).all(), "tệp desync không cùng trace"
        meta = m
    return np.array([rows[i]["trace_id"] for i in idx]), np.array([int(rows[i]["group_g1"]) for i in idx]), X


def summarize(y, scores, n_boot):
    """scores: {(điều kiện, mô hình): [điểm của từng seed]}. AUC trung bình seed và khoảng tin cậy 95%."""
    B = bootstrap(y, {(k, i): s for k, v in scores.items() for i, s in enumerate(v)}, n_boot, 0)
    mean_b = {k: np.mean([B[k, i] for i in range(len(v))], 0) for k, v in scores.items()}
    mean = {k: float(np.mean([fast_auc(y, s) for s in v])) for k, v in scores.items()}
    return mean, mean_b


def main(mode, out):
    assert mode in ("val", "test")
    out = Path(out)
    if (out / "final.json").exists():
        sys.exit(f"{out}/final.json đã có. Đánh giá cuối chỉ chạy một lần.")
    started = now()
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    if mode == "test":
        dirty = subprocess.run(["git", "status", "--porcelain", "--", "src", "configs"], cwd=ROOT, capture_output=True, text=True).stdout
        assert not dirty, "commit mã và config trước khi mở final test"
    cfg, _ = load_config(ROOT / "configs/ml_v2.json")
    e5, _ = load_config(ROOT / "configs/e5_rehearsal.json")
    check_inputs(cfg)
    d = load_split(cfg)
    pipe = Pipeline(cfg["default_preprocessing"])
    Xtr = pipe.fit_transform(d["X"][d["tr"]])
    assert pipe.sha256() == "addf47955683f72fee4503daa086169b608cfd921636f5ed0d1da77a3d3f0d05"
    M = load_frozen(d, Xtr)
    # Trước khi mở tập đánh giá: mọi mô hình phải ra đúng ROC-AUC validation đã ghi.
    Xva = pipe.transform(d["X"][d["va"]])
    for k, (score, _, logged) in M.items():
        got = fast_auc(d["g1"][d["va"]], score(Xva))
        assert abs(got - logged) < 1e-4, (k, got, logged)

    ids, y, X = eval_set(mode, cfg, d)
    n_boot = cfg["bootstrap"]
    out.mkdir(parents=True, exist_ok=True)

    # T36: trace gốc, ngưỡng đã khóa
    Z = pipe.transform(X[0])
    S = {k: score(Z) for k, (score, _, _) in M.items()}
    per_seed = []
    for (m, s), v in S.items():
        r = metrics(y, v, M[m, s][1])
        per_seed.append([m, s, *(round(r[c], 6) for c in ("roc_auc", "pr_auc", "balanced_accuracy")), M[m, s][1], round(M[m, s][2], 6)])
    write_csv(out / "t36_tung_seed.csv", ["mo_hinh", "seed", "roc_auc", "pr_auc", "balanced_accuracy", "nguong", "val_roc_auc"], per_seed)
    mean, mean_b = summarize(y, {m: [v for (n, _), v in S.items() if n == m] for m in MODELS}, n_boot)
    table = []
    for m in MODELS:
        r = [x for x in per_seed if x[0] == m]
        val = float(np.mean([x[6] for x in r]))
        table.append([m, round(mean[m], 4), *(round(v, 4) for v in ci(mean_b[m])), round(float(np.mean([x[3] for x in r])), 4),
                      round(float(np.mean([x[4] for x in r])), 4), round(val, 4), round(mean[m] - val, 4)])
    write_csv(out / "t36_tong_hop.csv", ["mo_hinh", "roc_auc", "ci95_duoi", "ci95_tren", "pr_auc", "balanced_accuracy", "val_roc_auc", "chenh_lech"], table)
    write_csv(out / "t36_cap.csv", ["mo_hinh_1", "mo_hinh_2", "delta_auc", "ci95_duoi", "ci95_tren"],
              [[a, b, round(mean[a] - mean[b], 4), *(round(v, 4) for v in ci(mean_b[a] - mean_b[b]))]
               for a, b in (("cnn_head", "logreg"), ("cnn_head", "mlp"), ("cnn_head", "rf"), ("mlp", "logreg"), ("rf", "logreg"))])
    write_csv(out / "ids.csv", ["trace_id", "group_g1"], zip(ids, y))
    arrays = {f"{m}_seed{s}": v for (m, s), v in S.items()}

    # T33.2 (E5a): nhiễu Gauss theo độ lệch chuẩn từng mẫu trên train
    sd = d["X"][d["tr"]].astype(np.float32).std(0)
    noisy = {}
    for k in e5["noise_k"]:
        for ns in e5["noise_seeds"][:1 if k == 0 else None]:
            Zk = pipe.transform(X[0].astype(np.float32) + k * sd * np.random.default_rng(ns).standard_normal(X[0].shape, dtype=np.float32))
            for (m, s), (score, _, _) in M.items():
                if m in e5["models"]:
                    v = score(Zk)
                    noisy.setdefault((k, m), []).append(v)
                    arrays[f"nhieu_k{k}_ns{ns}_{m}_seed{s}"] = v
    # T34: desync chính thức của ASCAD, mô hình và tiền xử lý giữ nguyên
    shifted = {}
    for D in (0, 50, 100):
        Zd = pipe.transform(X[D])
        for (m, s), (score, _, _) in M.items():
            if m in e5["models"]:
                v = score(Zd)
                shifted.setdefault((D, m), []).append(v)
                arrays[f"desync{D}_{m}_seed{s}"] = v
    curves = {}
    for fname, level, data in (("e5a_nhieu.csv", "k", noisy), ("e5b_desync.csv", "D", shifted)):
        mu, mb = summarize(y, data, n_boot)
        curves[level] = {key: (mu[key], *ci(mb[key])) for key in data}
        write_csv(out / fname, [level, "mo_hinh", "roc_auc", "ci95_duoi", "ci95_tren"], [[a, m, *(round(v, 4) for v in c)] for (a, m), c in curves[level].items()])
    np.savez_compressed(out / "scores.npz", y=y, trace_id=ids, **arrays)

    fig, ax = plt.subplots(1, 2, figsize=(7.2, 3), sharey=True)
    for a, level, xl, title in ((ax[0], "k", "Mức nhiễu k (lần độ lệch chuẩn)", "Nhiễu Gauss"), (ax[1], "D", "Desync tối đa D (mẫu)", "ASCAD desync")):
        for m, c, mk in zip(e5["models"], (ORANGE, AQUA, BLUE), "s^o"):
            lv = sorted({x for x, n in curves[level] if n == m})
            v = np.array([curves[level][x, m] for x in lv])
            a.errorbar(lv, v[:, 0], yerr=[v[:, 0] - v[:, 1], v[:, 2] - v[:, 0]], color=c, marker=mk, ms=5, lw=1.4, label=NAMES[m])
        a.axhline(0.5, color=MUTED, lw=0.8, ls="--")
        a.set(xlabel=xl, title=title)
    ax[0].set_ylabel("ROC-AUC" + (" final test" if mode == "test" else " validation"))
    ax[1].legend(fontsize=8)
    save(fig, out / "hinh_do_ben.png")

    write_json(out / "final.json", {"mode": mode, "started_at": started, "finished_at": now(), "command": f"python -m src.run_final {mode} {out.name}",
               "code_commit": commit, "script_sha256": sha256(__file__), "final_test_read": mode == "test", "n_eval": len(y),
               "n_positive": int(y.sum()), "ids_sha256": sha256(out / "ids.csv"), "bootstrap": n_boot, "environment": env()})
    for r in table:
        print(r)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
