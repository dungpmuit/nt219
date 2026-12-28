#!/usr/bin/env python3
"""T20.1 · Kiem tra duong tat tu metadata.

ROC-AUC khi chi dung chi so trace, trung binh/do lech chuan cua trace,
plaintext[2] va desync de doan nhan G1 tren tap validation can bang.
So sanh voi khoang 95% cua phan phoi AUC null (n1=n0).

Dung:
    python -m src.qc.check_metadata_shortcut configs/e1.json experiments/logs/t20.1-metadata-shortcut.json
"""
import json
import math
import sys
from pathlib import Path

import h5py
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

from src.data.dev import check_inputs, load_config, load_dev
from src.runlog import env, now, write_json

ROOT = Path(__file__).resolve().parents[2]


def auc_null_ci(n0, n1, alpha=0.05):
    """Khoang tin cay hai phia cua AUC duoi gia thuyet null (AUC=0.5)."""
    q1 = 0.5 / (2 - 0.5)
    q2 = 2 * 0.5**2 / (1 + 0.5)
    var = (1 + (n1 - 1) * q1 + (n0 - 1) * q2) / (n0 * n1)
    z = -math.log(alpha / 2)  # approx normal, but use proper z
    # exact z for two-sided alpha
    import scipy.stats
    z = scipy.stats.norm.ppf(1 - alpha / 2)
    se = math.sqrt(var)
    return float(0.5 - z * se), float(0.5 + z * se)


def run(cfg_path, out_path):
    started = now()
    cfg, cfg_sha = load_config(cfg_path)
    check_inputs(cfg)
    d = load_dev(cfg)

    # --- Lay metadata tu h5 ---
    with h5py.File(ROOT / cfg["dataset"], "r") as f:
        pt = f["Profiling_traces/metadata"]["plaintext"][:]   # (50000, 16) uint8
        ds = f["Profiling_traces/metadata"]["desync"][:].ravel().astype(np.float32)

    X_raw = d["X"]  # (50000, 700) int8
    g1 = d["g1"]
    split = d["split"]
    idx_arr = d["index"]  # 0..49999

    # Tinh feature tu trace
    trace_mean = X_raw.astype(np.float32).mean(1)
    trace_std  = X_raw.astype(np.float32).std(1)
    pt2 = pt[:, 2].astype(np.float32)   # plaintext byte 2

    # --- Can bang A/B tren validation ---
    rng = np.random.default_rng(0)
    val_mask = split == "val"
    val_A = np.where(val_mask & (g1 == 0))[0]
    val_B = np.where(val_mask & (g1 == 1))[0]
    n_val = min(len(val_A), len(val_B))
    val_A_sel = rng.permutation(val_A)[:n_val]
    val_B_sel = rng.permutation(val_B)[:n_val]
    val_idx = np.sort(np.concatenate([val_A_sel, val_B_sel]))
    n0, n1 = int((g1[val_idx] == 0).sum()), int((g1[val_idx] == 1).sum())
    ci_lo, ci_hi = auc_null_ci(n0, n1, alpha=0.05)

    features = {
        "chi_so_trace":    idx_arr.astype(np.float32),
        "trung_binh_trace": trace_mean,
        "do_lech_chuan_trace": trace_std,
        "plaintext_byte2": pt2,
        "desync":          ds,
    }

    # --- Train ---
    train_mask = split == "train"
    train_A = np.where(train_mask & (g1 == 0))[0]
    train_B = np.where(train_mask & (g1 == 1))[0]
    n_tr = min(len(train_A), len(train_B))
    tr_A_sel = rng.permutation(train_A)[:n_tr]
    tr_B_sel = rng.permutation(train_B)[:n_tr]
    tr_idx = np.sort(np.concatenate([tr_A_sel, tr_B_sel]))

    results = []
    for feat_name, feat_vec in features.items():
        Xtr = feat_vec[tr_idx].reshape(-1, 1)
        Xva = feat_vec[val_idx].reshape(-1, 1)
        ytr = g1[tr_idx]
        yva = g1[val_idx]

        sc = StandardScaler().fit(Xtr)
        Xtr_s, Xva_s = sc.transform(Xtr), sc.transform(Xva)

        lr = LogisticRegression(C=1.0, max_iter=1000, random_state=0).fit(Xtr_s, ytr)
        auc = float(roc_auc_score(yva, lr.decision_function(Xva_s)))
        vuot_ci = auc < ci_lo or auc > ci_hi
        results.append({
            "dac_trung": feat_name,
            "roc_auc": round(auc, 4),
            "ngoai_khoang_95": vuot_ci,
        })
        print(f"  {feat_name:30s}: AUC={auc:.4f}  {'VUOT' if vuot_ci else 'ok'}")

    # --- Tat ca feature ket hop ---
    all_feat = np.column_stack([v[tr_idx] for v in features.values()])
    all_feat_va = np.column_stack([v[val_idx] for v in features.values()])
    sc2 = StandardScaler().fit(all_feat)
    lr2 = LogisticRegression(C=1.0, max_iter=1000, random_state=0).fit(sc2.transform(all_feat), g1[tr_idx])
    auc_all = float(roc_auc_score(g1[val_idx], lr2.decision_function(sc2.transform(all_feat_va))))
    vuot_all = auc_all < ci_lo or auc_all > ci_hi
    results.append({
        "dac_trung": "tat_ca_ket_hop",
        "roc_auc": round(auc_all, 4),
        "ngoai_khoang_95": vuot_all,
    })
    print(f"  {'tat_ca_ket_hop':30s}: AUC={auc_all:.4f}  {'VUOT' if vuot_all else 'ok'}")

    n_vuot = sum(1 for r in results if r["ngoai_khoang_95"])
    out = {
        "task": "T20.1",
        "started_at": started,
        "finished_at": now(),
        "command": f"python -m src.qc.check_metadata_shortcut {cfg_path} {out_path}",
        "config_sha256": cfg_sha,
        "final_test_read": False,
        "n_val_per_group": n_val,
        "n_val_total": n_val * 2,
        "null_ci_95": {"lo": round(ci_lo, 4), "hi": round(ci_hi, 4)},
        "n_features_vuot_ci": n_vuot,
        "ket_luan": (
            "Khong co dac trung nao doan nhan G1 tot hon ngau nhien tren validation can bang."
            if n_vuot == 0 else
            f"{n_vuot} dac trung vuot khoang 95% null — can xem xet truoc T23."
        ),
        "results": results,
        "env": env(),
    }
    write_json(out_path, out)
    print(f"\nKet qua: {n_vuot}/{len(results)} dac trung vuot khoang 95%")
    print(f"CI 95%: [{ci_lo:.4f}, {ci_hi:.4f}]")
    return 0 if n_vuot == 0 else 1


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    raise SystemExit(run(sys.argv[1], sys.argv[2]))
