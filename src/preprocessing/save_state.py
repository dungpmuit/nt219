#!/usr/bin/env python3
"""Lưu tham số z-score khớp trên train để dùng lại khi đánh giá và demo.

Dùng:  python -m src.preprocessing.save_state configs/ml_v1.json experiments/logs/ml/checkpoints/preprocess.npz
"""
import sys

import numpy as np

from src.data.dev import check_inputs, load_config
from src.preprocessing.pipeline import Pipeline
from src.train import load_split

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    cfg, _ = load_config(sys.argv[1])
    check_inputs(cfg)
    d = load_split(cfg)
    pipe = Pipeline(cfg["default_preprocessing"])
    pipe.fit_transform(d["X"][d["tr"]])
    mean, std = pipe.params[0]
    np.savez(sys.argv[2], mean=mean, std=std)
    print(pipe.sha256())
