import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

from .ascad_loader import read_trace


DATASET_SHA256 = "f56625977fb6db8075ab620b1f3ef49a2a349ae75511097505855376e9684f91"
MANIFEST_SHA256 = "6da2e0ee7269fe9122c2156fa922eca009b696293f5393615de2b7e0d4adcd76"
EXPECTED_COUNTS = {
    "train": {"0": 20_015, "1": 19_985},
    "val": {"0": 5_004, "1": 4_996},
    "final_test": {"0": 4_940, "1": 5_060},
}
REQUIRED_FIELDS = {
    "trace_id", "raw_index", "source_group", "source_index",
    "n_samples", "desync", "group_g1", "split", "qc_flag",
}
SAMPLE_IDS = ("ascad_fk_000000", "ascad_fk_024999", "ascad_fk_049999")


def verify_checksum(path, expected):
    with path.open("rb") as handle:
        actual = hashlib.file_digest(handle, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}: {actual}")
    return actual


def verify_manifest(path):
    seen = set()
    counts = {split: Counter() for split in EXPECTED_COUNTS}
    sample_rows = {}

    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED_FIELDS - set(reader.fieldnames or ())
        if missing:
            raise ValueError(f"Missing manifest fields: {', '.join(sorted(missing))}")

        for line_number, row in enumerate(reader, start=2):
            trace_id = row["trace_id"]
            index = int(row["raw_index"])
            split, label = row["split"], row["group_g1"]
            prefix = f"Manifest line {line_number}, trace_id={trace_id}"
            if not 0 <= index < 60_000 or trace_id != f"ascad_fk_{index:06d}":
                raise ValueError(f"{prefix}: invalid ID or raw_index")
            if trace_id in seen:
                raise ValueError(f"{prefix}: duplicate trace_id")
            if split not in EXPECTED_COUNTS or label not in ("0", "1"):
                raise ValueError(f"{prefix}: invalid split or G1 label")

            profiling = index < 50_000
            group = "Profiling_traces" if profiling else "Attack_traces"
            source_index = index if profiling else index - 50_000
            expected = {
                "source_group": group,
                "source_index": str(source_index),
                "n_samples": "700",
                "desync": "0",
                "qc_flag": "ok",
            }
            for key, value in expected.items():
                if row[key] != value:
                    raise ValueError(f"{prefix}: {key}={row[key]!r}, expected {value!r}")

            if profiling != (split in ("train", "val")):
                raise ValueError(f"{prefix}: split inconsistent with source group")
            seen.add(trace_id)
            counts[split][label] += 1
            if trace_id in SAMPLE_IDS:
                sample_rows[trace_id] = row

    if len(seen) != 60_000:
        raise ValueError(f"Expected 60,000 unique IDs, found {len(seen)}")
    if counts != EXPECTED_COUNTS:
        raise ValueError(f"G1 counts differ from T07.1: {counts}")
    return counts, sample_rows


def inspect_sample(dataset_path, trace_id, manifest_row):
    trace, metadata = read_trace(dataset_path, trace_id)
    if trace.shape != (700,) or str(trace.dtype) != "int8":
        raise ValueError(f"{trace_id}: unexpected shape or dtype")
    lower, upper = int(trace.min()), int(trace.max())
    if lower < -128 or upper > 127 or metadata["desync"] != 0:
        raise ValueError(f"{trace_id}: sample range or desync is invalid")

    if manifest_row is not None:
        for key in ("trace_id", "source_group", "source_index", "desync"):
            if str(metadata[key]) != manifest_row[key]:
                raise ValueError(f"{trace_id}: loader/manifest mismatch for {key}")

    return {
        **metadata,
        "shape": list(trace.shape),
        "dtype": str(trace.dtype),
        "min": lower,
        "max": upper,
    }


def main():
    import sys
    from src.runlog import env, now, write_json

    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--out", type=Path, help="Duong dan file log JSON")
    args = parser.parse_args()

    started = now()
    config_bytes = args.config.read_bytes()
    config_sha = hashlib.sha256(config_bytes).hexdigest()
    cmd = (
        f"python -m src.data.audit_ascad --config {args.config}"
        + (f" --manifest {args.manifest}" if args.manifest else "")
        + (f" --out {args.out}" if args.out else "")
    )

    result = {
        "task": "T13.2",
        "started_at": started,
        "command": cmd,
        "config_sha256": config_sha,
        "final_test_read": False,
        "status": "PARTIAL",
        "manifest": "not supplied",
    }
    exit_code = 0
    try:
        config = json.loads(config_bytes.decode("utf-8-sig"))
        dataset_path = Path(config["dataset_path"])
        result["dataset_sha256"] = verify_checksum(dataset_path, DATASET_SHA256)
        sample_rows = {}
        if args.manifest is not None:
            manifest_sha256 = verify_checksum(args.manifest, MANIFEST_SHA256)
            counts, sample_rows = verify_manifest(args.manifest)
            result["manifest"] = {
                "sha256": manifest_sha256,
                "unique_ids": 60_000,
                "g1_counts": counts,
            }

        result["profiling_samples_checked"] = [
            inspect_sample(dataset_path, trace_id, sample_rows.get(trace_id))
            for trace_id in SAMPLE_IDS
        ]
        if args.manifest is not None:
            result["status"] = "PASS"
    except (OSError, KeyError, IndexError, ValueError, TypeError) as error:
        result["status"] = "FAIL"
        result["error"] = str(error)
        exit_code = 1

    result["finished_at"] = now()
    result["env"] = env()

    if args.out is not None:
        write_json(args.out, result)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
