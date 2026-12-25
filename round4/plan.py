"""Generate the fixed Round 4 assignments on stdout. Standard library only."""
import csv
import sys
from pathlib import Path

SEEDS = (104729,)
DEEP = {"015", "027", "054"}
SCALE = {"029", "055"}
TRANSFER = {"014", "020", "021", "022", "035", "039", "044", "046", "057"}
RATES = {"lora16": 1e-4, "lora4": 1e-4, "dense": 1e-4, "full": 1e-4,
         "lora4_low": 1e-5, "full_low": 1e-5}


def assignments():
    with Path(__file__).with_name("tasks.csv").open(encoding="utf8") as f:
        tasks = list(csv.DictReader(f))
    assert len({t["task"] for t in tasks}) == len(tasks) == 54
    assert len({t["task"][:3] for t in tasks}) == 51
    assert {t["task"] for t in tasks if t["deep_pool"]} == DEEP | SCALE | TRANSFER
    primary = ("lora4", "dense", "full")
    for phase, ids, size, methods, minimum in [
        ("P1", DEEP, 8192, primary, 8192),
        ("P2", DEEP, 8192, ("lora4_low", "full_low"), 8192),
        ("P3", SCALE, 8192, ("lora4", "dense"), 8192),
        ("P4", DEEP, 32768, primary, 8192),
        ("P5", TRANSFER, 8192, primary, 8192),
        ("P6", DEEP, 8192, ("lora16",), 8192),
    ]:
        for t in tasks:
            task = t["task"]
            if task not in ids:
                continue
            for coord in ("native", "change_a", "change_b"):
                if phase == "P3" and coord == "change_a":
                    continue
                for method in methods:
                    for seed in SEEDS:
                        uid = f"r4-{phase}-{task}-{size}-{method}-{t[coord]}-{seed}"
                        keep = phase == "P1" and coord == "change_b"
                        yield (uid, phase, task, t["model"], t[coord], seed,
                               t["deep_pool"], size, method, RATES[method], 32768 if keep else minimum, 32768)


if __name__ == "__main__":
    rows = list(assignments())
    assert len(rows) == len(set(r[0] for r in rows)) == 170
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("run_id phase task model coordinate seed pool train_size method lr required_steps cap".split())
    writer.writerows(rows)
