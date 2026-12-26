#!/usr/bin/env python3
"""T20–T22: majority/chance, ngưỡng một mẫu, audit shortcut, đối chứng xáo nhãn và G2.

Dùng:  python -m src.run_checks configs/ml_v1.json experiments/logs/ml
Cần có logreg.json và cnn.json từ src.run_ml.
"""
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

from src.baselines.welch import welch
from src.data.dev import check_inputs, load_config, N_DEV
from src.evaluate import best_threshold, fast_auc, metrics
from src.preprocessing.pipeline import Pipeline
from src.runlog import env, now, write_csv, write_json
from src.train import fit, load_split


def main(cfg_path, out):
    import h5py
    out = Path(out)
    started = now()
    cfg, cfg_sha = load_config(cfg_path)
    check_inputs(cfg)
    d = load_split(cfg)
    tr, va, X, g1, g2 = d["tr"], d["va"], d["X"], d["g1"], d["g2"]
    pipe = Pipeline(cfg["default_preprocessing"])
    Xtr, Xva = pipe.fit_transform(X[tr]), pipe.transform(X[va])
    ytr, yva = g1[tr], g1[va]
    n1, n0 = int(yva.sum()), int((yva == 0).sum())
    se = float(np.sqrt((n1 + n0 + 1) / (12 * n1 * n0)))  # sai số chuẩn của AUC khi không có tín hiệu
    res = {"chance": {"se_auc_under_null": se, "interval_95": [0.5 - 1.96 * se, 0.5 + 1.96 * se]}}

    # T22
    maj = np.zeros(len(yva))
    res["majority"] = metrics(yva, maj, 0.0)
    t = welch(X[tr], ytr)[0]
    k = int(np.abs(t).argmax())
    s = np.sign(t[k]) * Xva[:, k]
    res["one_sample_threshold"] = {"sample": k, "chosen_on": "train", **metrics(yva, s, best_threshold(yva, s))}

    # T20: đặc trưng không phải hình dạng tín hiệu có đoán được nhãn không
    with h5py.File(cfg["dataset"], "r") as f:
        meta = f["Profiling_traces/metadata"][:]
    assert len(meta) == N_DEV
    half = np.arange(N_DEV)
    feats = {"chi_so_trace": half[:, None], "muc_va_do_lech_chuan_cua_trace": np.stack([X.mean(1), X.std(1)], 1),
             "plaintext_16_byte": meta["plaintext"], "plaintext_byte_2": meta["plaintext"][:, 2:3], "desync": meta["desync"].reshape(-1, 1)}
    res["shortcut"] = {}
    for name, F in feats.items():
        m = HistGradientBoostingClassifier(random_state=0).fit(F[tr], ytr)
        res["shortcut"][name] = float(fast_auc(yva, m.predict_proba(F[va])[:, 1]))
    H = {h.tobytes() for h in X[tr]}
    res["duplicates_train_val"] = sum(v.tobytes() in H for v in X[va])
    P = {p.tobytes() for p in meta["plaintext"][tr]}
    res["plaintext_repeated_train_val"] = sum(p.tobytes() in P for p in meta["plaintext"][va])
    # Tham số tiền xử lý không đổi khi thay toàn bộ validation
    p2 = Pipeline(cfg["default_preprocessing"])
    p2.fit_transform(X[tr])
    p2.transform(X[va][::-1] * 0)
    res["preprocessing_fit_on_train_only"] = p2.sha256() == pipe.sha256()

    # G2 với đúng mô hình đã chọn
    logreg = json.loads((out / "logreg.json").read_text(encoding="utf-8"))["chosen"]
    cnn = json.loads((out / f"{cfg['cnn_model']}.json").read_text(encoding="utf-8"))["chosen"]
    res["G2"] = {n: float(fast_auc(g2[va], fit(n, p, cfg, Xtr, g2[tr], Xva, g2[va], 0)[0](Xva))) for n, p in (("logreg", logreg), (cfg["cnn_model"], cnn))}
    print(json.dumps(res, ensure_ascii=False, indent=1), flush=True)

    # T21: xáo nhãn trong từng tập rồi huấn luyện lại từ đầu
    rng, rows = np.random.default_rng(0), []
    for i in range(cfg["permutation"]["logreg"]):
        a, b = rng.permutation(ytr), rng.permutation(yva)
        rows.append(["logreg", i, float(fast_auc(b, fit("logreg", logreg, cfg, Xtr, a, Xva, b, 0)[0](Xva)))])
    for i in cfg["permutation"]["cnn_seeds"]:
        a, b = rng.permutation(ytr), rng.permutation(yva)
        rows.append([cfg["cnn_model"], i, float(fast_auc(b, fit(cfg["cnn_model"], cnn, cfg, Xtr, a, Xva, b, i)[0](Xva)))])
    write_csv(out / "xao_nhan.csv", ["mo_hinh", "lan", "val_auc"], [[m, i, f"{a:.6f}"] for m, i, a in rows])
    for m in ("logreg", cfg["cnn_model"]):
        a = np.array([r[2] for r in rows if r[0] == m])
        res[f"permutation_{m}"] = {"n": len(a), "mean": float(a.mean()), "sd": float(a.std(ddof=1)), "min": float(a.min()), "max": float(a.max())}
    write_json(out / "checks.json", {"run_id": f"{cfg['id']}-checks", "started_at": started, "finished_at": now(),
               "command": f"python -m src.run_checks {cfg_path} {out}", "config_sha256": cfg_sha, "final_test_read": False, **res, "environment": env()})


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
