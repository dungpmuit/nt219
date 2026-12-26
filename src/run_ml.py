#!/usr/bin/env python3
"""E2 và E3 trên development.

Dùng:  python -m src.run_ml configs/ml.json logreg|rf|mlp|cnn|cnn_head experiments/logs/ml
Chọn cấu hình bằng ROC-AUC validation với seed đầu, rồi chạy cấu hình đó với mọi seed trong config.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import torch

from src.data.dev import check_inputs, load_config
from src.evaluate import best_threshold, fast_auc, metrics
from src.preprocessing.pipeline import Pipeline
from src.runlog import env, now, write_json
from src.train import fit, load_split


def main(cfg_path, name, out):
    out = Path(out)
    cfg, cfg_sha = load_config(cfg_path)
    check_inputs(cfg)
    started = now()
    d = load_split(cfg)
    pipe = Pipeline(cfg["default_preprocessing"])
    Xtr, Xva = pipe.fit_transform(d["X"][d["tr"]]), pipe.transform(d["X"][d["va"]])
    ytr, yva = d["g1"][d["tr"]], d["g1"][d["va"]]
    s0, runs, grid = cfg["seeds"][0], {}, []

    def run(params, seed):
        score, info, state = fit(name, params, cfg, Xtr, ytr, Xva, yva, seed)
        sva = score(Xva)
        r = {"params": params, "seed": seed, "train_auc": float(fast_auc(ytr, score(Xtr))),
             "val": metrics(yva, sva, best_threshold(yva, sva)), **info}
        print(name, params, seed, f"train {r['train_auc']:.4f} val {r['val']['roc_auc']:.4f}", info["train_seconds"], "s", flush=True)
        return r, sva, state

    for g in cfg["grids"][name]:
        runs[str(g)] = run(g, s0)
        grid.append(runs[str(g)][0])
    chosen = max(grid, key=lambda r: r["val"]["roc_auc"])["params"]
    final, scores = [], []
    (out / "checkpoints").mkdir(parents=True, exist_ok=True)
    for seed in cfg["seeds"]:
        r, sva, state = runs[str(chosen)] if seed == s0 else run(chosen, seed)
        if state is not None:
            path = out / "checkpoints" / (f"{name}_seed{seed}" + (".npz" if name == "logreg" else ".pt"))
            np.savez(path, **state) if name == "logreg" else torch.save(state, path)
            r = {**r, "checkpoint": path.name, "checkpoint_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
        final.append(r)
        scores.append(sva)
    np.savez_compressed(out / f"{name}_val_scores.npz", scores=np.stack(scores), y=yva, trace_id=d["trace_id"][d["va"]])
    aucs = [r["val"]["roc_auc"] for r in final]
    write_json(out / f"{name}.json", {
        "run_id": f"{cfg['id']}-{name}", "started_at": started, "finished_at": now(), "command": f"python -m src.run_ml {cfg_path} {name} {out}",
        "config_sha256": cfg_sha, "final_test_read": False, "n_train": len(ytr), "n_val": len(yva), "input_length": Xtr.shape[1],
        "train_ids_sha256": hashlib.sha256("\n".join(d["trace_id"][d["tr"]]).encode()).hexdigest(),
        "val_ids_sha256": hashlib.sha256("\n".join(d["trace_id"][d["va"]]).encode()).hexdigest(),
        "preprocessing": pipe.steps, "preprocessing_sha256": pipe.sha256(), "chosen": chosen,
        "val_auc_mean": float(np.mean(aucs)), "val_auc_sd": float(np.std(aucs, ddof=1)), "grid": grid, "seeds": final, "environment": env()})


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
