import argparse
import json
import re
from pathlib import Path

import h5py


def read_trace(dataset_path, trace_id):
    match = re.fullmatch(r"ascad_fk_([0-9]{6})", trace_id)
    if match is None:
        raise ValueError(f"Invalid trace_id: {trace_id}")

    raw_index = int(match.group(1))
    if raw_index < 50_000:
        group_name = "Profiling_traces"
        source_index = raw_index
    else:
        group_name = "Attack_traces"
        source_index = raw_index - 50_000

    with h5py.File(dataset_path, "r") as archive:
        group = archive[group_name]
        traces = group["traces"]
        metadata = group["metadata"]

        if "desync" not in (metadata.dtype.names or ()):
            raise KeyError(f"Missing required field: {group_name}/metadata.desync")
        if traces.shape[0] != metadata.shape[0]:
            raise ValueError(f"Trace and metadata counts differ in {group_name}")
        if source_index >= traces.shape[0]:
            raise IndexError(f"Trace ID out of range: {trace_id}")

        trace = traces[source_index]
        desync = int(metadata.fields("desync")[source_index].item())

    return trace, {
        "trace_id": trace_id,
        "source_group": group_name,
        "source_index": source_index,
        "desync": desync,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("trace_ids", nargs="+")
    args = parser.parse_args()

    config = json.loads(args.config.read_text(encoding="utf-8-sig"))
    results = []

    for trace_id in args.trace_ids:
        trace, metadata = read_trace(config["dataset_path"], trace_id)
        results.append({
            **metadata,
            "n_samples": trace.size,
            "shape": list(trace.shape),
            "dtype": str(trace.dtype),
        })

    print(json.dumps({
        "status": "ok",
        "loaded_traces": len(results),
        "traces": results,
    }, indent=2))


if __name__ == "__main__":
    main()