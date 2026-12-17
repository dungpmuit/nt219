import hashlib
import json
import sys
from pathlib import Path
from uuid import uuid4

import h5py
import numpy as np


config_path = Path(sys.argv[1])
config_bytes = config_path.read_bytes().replace(b"\r\n", b"\n").replace(b"\r", b"\n")
config = json.loads(config_bytes.decode("utf-8-sig"))
rng = np.random.default_rng(config["seed"])

run_id = uuid4().hex
log = {
    "status": "ok",
    "run_id": run_id,
    "config_sha256": hashlib.sha256(config_bytes).hexdigest(),
    "config_hash_mode": "sha256-lf",
    "dataset": config["dataset"],
    "dataset_path": config["dataset_path"],
    "seed": config["seed"],
    "seed_check": rng.integers(0, 1000, size=3).tolist(),
    "python_version": sys.version.split()[0],
    "numpy_version": np.__version__,
    "h5py_version": h5py.__version__,
}

log_dir = Path(config["log_dir"])
log_dir.mkdir(parents=True, exist_ok=True)
log_path = log_dir / f"smoke-{run_id}.json"
log_path.write_text(json.dumps(log, indent=2) + "\n", encoding="utf-8")
print(f"OK - Log: {log_path}")