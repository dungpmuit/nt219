#!/usr/bin/env python3
"""Mã hóa lại plaintext trong tệp raw ASCAD và so với ciphertext đã ghi (T13, CR-01).

Dùng (từ thư mục gốc repo):  python tests/check_ascad_ciphertext.py <ATMega8515_raw_traces.h5>
Chỉ đọc metadata, không đọc trace. AES dùng lại từ test_aes_kat.py, bản đã đạt 286/286 vector.
Ghi log: experiments/logs/t13-ciphertext.json. Mã thoát 0 khi khớp hết, 1 khi có dòng lệch.
"""
import hashlib, json, sys
from pathlib import Path

import h5py

sys.dont_write_bytecode = True  # tránh sinh __pycache__ trong tests/
import test_aes_kat as kat

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / "experiments/logs/t13-ciphertext.json"


def main(raw_path):
    with h5py.File(raw_path, "r") as f:
        md = f["metadata"][:]
    keys = {bytes(k) for k in md["key"]}
    # Khóa cố định: chỉ mở rộng khóa một lần cho mỗi khóa khác nhau
    schedules = {k: kat.expand_key(k) for k in keys}
    kat.expand_key = lambda k: schedules[bytes(k)]
    bad = [i for i, r in enumerate(md)
           if kat.encrypt_block(bytes(r["key"]), bytes(r["plaintext"])) != bytes(r["ciphertext"])]
    log = {
        "task": "T13",
        "result": "PASS" if not bad else "FAIL",
        "file": Path(raw_path).name,
        "metadata_sha256": hashlib.sha256(md.tobytes()).hexdigest(),
        "rows": len(md),
        "distinct_keys": len(keys),
        "matched": len(md) - len(bad),
        "mismatched_first_20": bad[:20],
    }
    LOG.parent.mkdir(parents=True, exist_ok=True)
    LOG.write_bytes((json.dumps(log, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    print(f"{log['matched']}/{log['rows']} ciphertext khop -> {log['result']}")
    return 0 if not bad else 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1]))
