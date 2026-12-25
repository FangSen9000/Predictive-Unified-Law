"""Freeze one stream's validation forecasts using only a scheduled prefix (NumPy)."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

STEPS = (0, 1, 2, 5, 10, 20, 50, 100, 150, 200, 400, 800, 1024,
         1536, 2048, 3072, 4096, 5120, 6144, 7168, 8192, 12288,
         16384, 20480, 24576, 28672, 32768)
CUTS = (50, 200, 1024, 2048, 8192)
TARGETS = (200, 1024, 2048, 4096, 8192, 16384, 32768)


def forecast(steps, values, cap):
    cut = steps[-1]
    if (cut not in CUTS or cap != 32768
            or cut >= cap or tuple(steps) != tuple(b for b in STEPS if b <= cut)):
        raise ValueError("invalid checkpoint prefix or cap")
    v = np.asarray(values, dtype=float)
    if len(v) != len(steps) or not np.isfinite(v).all() or (v < 0).any() or v[0] <= 0:
        raise ValueError("invalid loss")
    future = [b for b in TARGETS if cut < b <= cap]
    t = np.geomspace(1e-3, 1e6, 4097)
    u = np.asarray(steps + future)[None, :] / t[:, None]
    families = {
        "reciprocal": u / (1 + u),
        "exponential": -np.expm1(-u),
        "sqrt_power": 1 - (1 + u) ** (-0.5),
        "squared_power": 1 - (1 + u) ** (-2.0),
    }
    result = {"cut": cut, "targets": future, "loss0": float(v[0])}
    for name, y in (("current", v / v[0]), ("best", np.minimum.accumulate(v) / v[0])):
        fits = {"carry": {"pred": [float(y[-1])] * len(future)}}
        for family, basis in families.items():
            a = basis[:, :len(v)]
            size = np.clip((a * (1-y)).sum(1) / (a*a).sum(1), 0, 1)
            mse = ((1 - size[:, None]*a - y)**2).mean(1)
            j = int(mse.argmin())
            fits[family] = dict(tau=float(t[j]), z=float(1-size[j]),
                                boundary=j in (0, len(t)-1) or size[j] in (0, 1),
                                mse=float(mse[j]),
                                pred=(1-size[j]*basis[j, len(v):]).tolist())
        result[name] = fits
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prefix", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--cap", required=True, type=int)
    args = parser.parse_args()
    raw = args.prefix.read_bytes()
    rows = list(csv.DictReader(raw.decode("utf8").splitlines()))
    if not rows or set(rows[0]) != {"stream_id", "step", "loss"} or len(
            {r["stream_id"] for r in rows}) != 1 or not rows[0]["stream_id"].strip():
        parser.error("supply one stream with stream_id,step,loss")
    result = forecast([int(r["step"]) for r in rows], [float(r["loss"]) for r in rows], args.cap)
    result.update(stream_id=rows[0]["stream_id"], prefix_sha256=hashlib.sha256(raw).hexdigest(),
                  script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    with args.output.open("x", encoding="utf8") as f:
        json.dump(result, f, indent=2, sort_keys=True, allow_nan=False)
        f.write("\n")
