"""Run after validation. Input JSON contains run_id, validation and training loss lists."""
import json
import math
import sys
from pathlib import Path

from forecast import STEPS
from plan import assignments

RUNS = {r[0]: r for r in assignments()}


def decide(run_id, validation, training):
    row = RUNS[run_id]
    step = len(training)
    if step not in STEPS or len(validation) != STEPS.index(step)+1:
        raise ValueError("need one training mean per update and validation at every scheduled step")
    if validation[0] <= 0 or any(not math.isfinite(v) or v < 0 for v in validation+training):
        raise ValueError("invalid loss, log as failed and investigate")
    y = [v/validation[0] for v in validation]
    minimum, cap = row[-2:]

    def state(t):
        i = STEPS.index(t)
        window = y[i-4:i+1]
        prior = sum(training[t-2048:t-1024])/1024
        recent = sum(training[t-1024:t])/1024
        change = (recent-prior)/max(prior, 1e-12)
        gain = min(y[:i-3])-min(y[:i+1])
        spread = max(window)-min(window)
        status = "active"
        if min(window[-3:]) > min(y[:i+1])+.02:
            status = "rebound" if change < 0 else "unstable"
        elif spread <= .01 and gain <= .005 and abs(change) <= .01:
            status = "plateau"
        return dict(step=t, status=status, spread=spread, gain=gain, train_change=change)

    checks = [state(t) for t in STEPS if 8192 <= t <= step]
    confirmed = (len(checks) >= 2 and checks[-1]["status"] in ("plateau", "rebound")
                 and checks[-1]["status"] == checks[-2]["status"])
    reason = "continue"
    if confirmed and step >= minimum:
        reason = checks[-1]["status"]
    elif step >= cap:
        reason = "budget_end"
    return dict(run_id=run_id, step=step, stop=reason != "continue", reason=reason,
                minimum=minimum, decisions=checks)


if __name__ == "__main__":
    print(json.dumps(decide(**json.loads(Path(sys.argv[1]).read_text())), indent=2))
