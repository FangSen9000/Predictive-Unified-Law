"""Generate the fixed Round 4 assignments on stdout. Standard library only."""
import csv
import sys
from pathlib import Path

SEEDS = (104729,)
DEEP = {"015", "027", "054"}
SCALE = {"029", "055"}
RATES = {"lora4": 1e-4, "dense": 1e-4, "full": 1e-4,
         "lora4_low": 1e-5, "full_low": 1e-5}


def assignments():
    with Path(__file__).with_name("tasks.csv").open(encoding="utf8") as f:
        tasks = list(csv.DictReader(f))
    assert len({t["task"] for t in tasks}) == len(tasks) == 54
    assert len({t["task"][:3] for t in tasks}) == 51
    assert {t["task"] for t in tasks if t["deep_pool"]} == DEEP | SCALE
    for phase, methods in [("P1", ("lora4", "dense", "full")),
                           ("P2", ("lora4_low", "full_low")),
                           ("P3", ("lora4", "dense"))]:
        for t in tasks:
            task = t["task"]
            if task not in (SCALE if phase == "P3" else DEEP):
                continue
            for method in methods:
                for coord in ("native", "change_a", "change_b"):
                    if phase == "P3" and coord == "change_a":
                        continue
                    for seed in SEEDS:
                        uid = f"r4-{phase}-{task}-8192-{method}-{t[coord]}-{seed}"
                        yield (uid, phase, task, t["model"], t[coord], seed,
                               t["deep_pool"], 8192, method, RATES[method], 16384 if phase == "P1" else 8192, 32768)


if __name__ == "__main__":
    rows = list(assignments())
    assert len(rows) == len(set(r[0] for r in rows)) == 53
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("run_id phase task model coordinate seed pool train_size method lr required_steps cap".split())
    writer.writerows(rows)
