#!/usr/bin/env python3
"""Khớp mọi pipeline trong config trên train và ghi SHA-256 của tham số.

Dùng:  python -m src.preprocessing.fit_hashes configs/preprocess.json experiments/logs/t19.1-preprocess.json
"""
import json
import sys

from src.data.dev import check_inputs, load_config
from src.preprocessing.pipeline import Pipeline
from src.train import load_split

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    cfg, cfg_sha = load_config(sys.argv[1])
    base, base_sha = load_config(cfg["base_config"])
    out = {"config_sha256": cfg_sha, "base_config_sha256": base_sha, "final_test_read": False, "pipelines": {}}
    loaded = {}
    for name, p in cfg["pipelines"].items():
        c = {**base, **{k: p[k] for k in ("dataset", "dataset_sha256") if k in p}}
        if c["dataset"] not in loaded:
            check_inputs(c)
            loaded[c["dataset"]] = load_split(c)
        d = loaded[c["dataset"]]
        pipe = Pipeline(p["steps"])
        pipe.fit_transform(d["X"][d["tr"]])
        out["pipelines"][name] = {"steps": p["steps"], "dataset": c["dataset"], "n_train": len(d["tr"]), "sha256": pipe.sha256()}
        print(name, pipe.sha256())
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        f.write(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
