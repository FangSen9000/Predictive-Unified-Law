"""Score a frozen prefix on the same stream. CSV columns: stream_id,step,loss."""
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

from forecast import STEPS


def scores(frozen, prefix, records):
    if hashlib.sha256(prefix).hexdigest() != frozen["prefix_sha256"]:
        raise ValueError("prefix hash mismatch")
    original = list(csv.DictReader(prefix.decode().splitlines()))
    if records[:len(original)] != original or int(original[-1]["step"]) != frozen["cut"]:
        raise ValueError("changed history")
    if any(r["stream_id"] != frozen["stream_id"] for r in records):
        raise ValueError("mixed streams")
    steps = [int(r["step"]) for r in records]
    if tuple(steps) != STEPS[:len(steps)]:
        raise ValueError("missing or unordered checkpoints")
    losses = [float(r["loss"]) for r in records]
    if losses[0] != frozen["loss0"] or any(not math.isfinite(v) or v < 0 for v in losses):
        raise ValueError("invalid loss")
    for j, target in enumerate(frozen["targets"]):
        for mode in ("current", "best"):
            for model, fit in frozen[mode].items():
                row = dict(stream_id=frozen["stream_id"], cut=frozen["cut"], target=target,
                           mode=mode, model=model, prediction=fit["pred"][j], observed=None,
                           signed_pp=None, absolute_pp=None, status="unreached",
                           log_line_residual=None, boundary=fit.get("boundary"))
                if target in steps:
                    i = steps.index(target)
                    y = (losses[i] if mode == "current" else min(losses[:i+1]))/losses[0]
                    error = 100*(fit["pred"][j]-y)
                    row.update(observed=y, signed_pp=error, absolute_pp=abs(error), status="observed")
                    if model == "reciprocal":
                        if fit["z"] >= 1 or y <= fit["z"]:
                            row["status"] = "observed_log_undefined"
                        else:
                            row["log_line_residual"] = (math.log((y-fit["z"])/(1-fit["z"]))
                                                        + math.log1p(target/fit["tau"]))
                yield row


if __name__ == "__main__":
    frozen, prefix, trajectory = map(Path, sys.argv[1:])
    rows = list(scores(json.loads(frozen.read_text()), prefix.read_bytes(),
                       list(csv.DictReader(trajectory.read_text().splitlines()))))
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
