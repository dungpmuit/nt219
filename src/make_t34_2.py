#!/usr/bin/env python3
"""T34.2: Đối chiếu E5b tự dịch (e5_thu.csv) với ASCAD_desync50/100 trên tập validation.

Dùng:
  python -m src.make_t34_2 --from-saved
  python -m src.make_t34_2
Không đọc final test (final_test_read: false).
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from src.evaluate import fast_auc
from src.runlog import env, now


def _load_self_shifted(e5_csv: Path) -> dict:
    buckets = {}
    with e5_csv.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["phep_thu"] != "dich":
                continue
            if row["seed_mo_hinh"] != "0":
                continue
            key = (row["mo_hinh"], int(row["muc"]))
            buckets.setdefault(key, []).append(float(row["val_auc"]))
    out = {}
    for key, vals in buckets.items():
        arr = np.array(vals, dtype=np.float64)
        out[key] = {
            "n": int(len(arr)),
            "mean": float(arr.mean()),
            "sd": float(arr.std(ddof=1)) if len(arr) > 1 else 0.0,
        }
    return out


def _evaluate_from_raw(ml_dir: Path, e3_dir: Path, scores_path: Path) -> None:
    import torch

    from src.data.dev import load_config
    from src.models import nets
    from src.preprocessing.pipeline import Pipeline
    from src.train import _torch_scores, load_split

    cfg_v1, _ = load_config("configs/ml_v1.json")
    cfg_v2, _ = load_config("configs/ml_v2.json")

    d_orig = load_split(cfg_v1)
    d_d50 = load_split(cfg_v1, desync="50")
    d_d100 = load_split(cfg_v1, desync="100")

    pipe = Pipeline(cfg_v1["default_preprocessing"])
    pipe.fit_transform(d_orig["X"][d_orig["tr"]])
    Xva_orig = pipe.transform(d_orig["X"][d_orig["va"]])
    Xva_d50 = pipe.transform(d_d50["X"][d_d50["va"]])
    Xva_d100 = pipe.transform(d_d100["X"][d_d100["va"]])
    yva = d_orig["g1"][d_orig["va"]]

    lr_state = np.load(ml_dir / "checkpoints/logreg_seed0.npz")
    coef, intercept = lr_state["coef"], lr_state["intercept"]

    def lr_score(X):
        return (X @ coef + intercept).astype(np.float32)

    cnn_state = torch.load(e3_dir / "checkpoints/cnn_head_seed0.pt", map_location="cpu", weights_only=True)
    cnn = nets.cnn_head(Xva_orig.shape[1], 4, cfg_v2["neural"]["dropout"])
    cnn.load_state_dict(cnn_state)

    np.savez_compressed(
        scores_path,
        cnn_orig=_torch_scores(cnn, Xva_orig).astype(np.float32),
        cnn_d50=_torch_scores(cnn, Xva_d50).astype(np.float32),
        cnn_d100=_torch_scores(cnn, Xva_d100).astype(np.float32),
        lr_orig=lr_score(Xva_orig),
        lr_d50=lr_score(Xva_d50),
        lr_d100=lr_score(Xva_d100),
        g1=yva.astype(np.int64),
        val_src_idx=d_orig["va"].astype(np.int64),
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-saved", action="store_true", help="Dùng t34_2_scores.npz đã lưu, không đọc file H5.")
    ap.add_argument("--ml-dir", default="experiments/logs/ml")
    ap.add_argument("--e3-dir", default="experiments/logs/e3")
    ap.add_argument("--out", default="experiments/logs/ml/t34.2_summary.json")
    args = ap.parse_args()

    started = now()
    ml_dir = Path(args.ml_dir)
    e3_dir = Path(args.e3_dir)
    scores_path = ml_dir / "t34_2_scores.npz"
    e5_csv = ml_dir / "e5_thu.csv"

    if not args.from_saved:
        _evaluate_from_raw(ml_dir, e3_dir, scores_path)

    z = np.load(scores_path)
    y = z["g1"]
    self_shift = _load_self_shifted(e5_csv)

    official = {
        "cnn_head": {
            0: float(fast_auc(y, z["cnn_orig"])),
            50: float(fast_auc(y, z["cnn_d50"])),
            100: float(fast_auc(y, z["cnn_d100"])),
        },
        "logreg": {
            0: float(fast_auc(y, z["lr_orig"])),
            50: float(fast_auc(y, z["lr_d50"])),
            100: float(fast_auc(y, z["lr_d100"])),
        },
    }

    comparison = {}
    for model in ("cnn_head", "logreg"):
        comparison[model] = {}
        for D in (50, 100):
            s = self_shift[(model, D)]
            off = official[model][D]
            diff = off - s["mean"]
            z_score = diff / s["sd"] if s["sd"] > 0 else 0.0
            comparison[model][f"D{D}"] = {
                "official_auc": round(off, 5),
                "self_shifted_mean": round(s["mean"], 5),
                "self_shifted_sd": round(s["sd"], 5),
                "self_shifted_n": s["n"],
                "diff_official_minus_self": round(diff, 5),
                "diff_in_sd": round(float(z_score), 2),
            }

    payload = {
        "task": "T34.2",
        "mode": "from_saved" if args.from_saved else "from_raw",
        "started_at": started,
        "finished_at": now(),
        "command": "python -m src.make_t34_2 --from-saved" if args.from_saved else "python -m src.make_t34_2",
        "final_test_read": False,
        "n_validation": int(len(y)),
        "official_auc": {
            m: {f"D{d}": round(v, 5) for d, v in vals.items()}
            for m, vals in official.items()
        },
        "self_shifted_source": str(e5_csv.as_posix()),
        "saved_scores_source": str(scores_path.as_posix()),
        "comparison": comparison,
        "environment": env(),
    }

    out_path = Path(args.out)
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Written: {out_path}")
    for m, rows in comparison.items():
        for k, r in rows.items():
            print(
                f"  {m:8} {k}: official={r['official_auc']:.5f} "
                f"self={r['self_shifted_mean']:.5f}±{r['self_shifted_sd']:.5f} "
                f"diff={r['diff_official_minus_self']:+.5f} ({r['diff_in_sd']:+.2f} SD)"
            )


if __name__ == "__main__":
    main()
