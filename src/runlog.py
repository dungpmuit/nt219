"""Ghi log JSON và CSV theo một dạng chung (LF, UTF-8)."""
import csv
import datetime
import json
import platform
import sys
from pathlib import Path


def env():
    out = {"python": platform.python_version()}
    for name in ("numpy", "scipy", "sklearn", "torch", "h5py"):
        if name in sys.modules:
            out[name] = str(sys.modules[name].__version__)
    return out


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def write_json(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes((json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def write_csv(path, header, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
