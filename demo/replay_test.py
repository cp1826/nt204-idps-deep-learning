import json
from pathlib import Path
from time import perf_counter_ns

import numpy as np
import pandas as pd

from replay_idps import decide

results = Path("results")
config = json.loads(
    (results / "day5_locked_config.json").read_text(encoding="utf-8")
)
demo = config["demo"]
threshold = config["models"][demo["model"]]["thresholds"][demo["threshold_rule"]]

record_id = ["source_file", "source_row"]
flows = pd.read_parquet(results / "day6_mlp_test.parquet")
flows = flows.sort_values(record_id, ignore_index=True)
assert len(flows) == 190_130 and not flows.duplicated(record_id).any()
scores = flows["p_attack"].astype(float).tolist()

logs = {}
summary = []
for mode in ("IDS", "IPS"):
    for score in scores[:1_000]:
        decide(score, threshold, mode)

    alerts, actions, decision_ns = [], [], []
    for score in scores:
        start = perf_counter_ns()
        alert, action = decide(score, threshold, mode)
        elapsed = perf_counter_ns() - start
        alerts.append(alert)
        actions.append(action)
        decision_ns.append(elapsed)

    log = flows.assign(
        replay_order=np.arange(1, len(flows) + 1),
        mode=mode,
        threshold=threshold,
        alert=alerts,
        action=actions,
        decision_ns=decision_ns,
    )
    logs[mode] = log

    # Use the true label only after decisions have been recorded.
    attack = log["target"].eq(1)
    dropped = log["action"].eq("Drop")
    summary.append({
        "mode": mode,
        "flows": len(log),
        "alerts": int(log["alert"].sum()),
        "drops": int(dropped.sum()),
        "attack_drops": int((dropped & attack).sum()),
        "benign_drops": int((dropped & ~attack).sum()),
        "attack_drop_rate": dropped[attack].mean(),
        "benign_drop_rate": dropped[~attack].mean(),
        "p95_decision_us": np.percentile(decision_ns, 95) / 1_000,
    })

assert logs["IDS"]["action"].eq("Allow").all()
np.testing.assert_array_equal(logs["IDS"]["alert"], logs["IPS"]["action"].eq("Drop"))

metrics = pd.read_csv(results / "day6_test_metrics.csv")
reference = metrics.loc[
    metrics["model"].eq(demo["model"]) & metrics["rule"].eq(demo["threshold_rule"])
].iloc[0]
ips = summary[1]
assert ips["attack_drops"] == reference["TP"]
assert ips["benign_drops"] == reference["FP"]
np.testing.assert_allclose(
    [ips["attack_drop_rate"], ips["benign_drop_rate"]],
    [reference["recall"], reference["FPR"]],
    rtol=0,
    atol=1e-12,
)

for mode, log in logs.items():
    log.to_parquet(results / f"day7_{mode.lower()}_log.parquet", index=False)
table = pd.DataFrame(summary)
table.to_csv(results / "day7_replay_summary.csv", index=False)

print(table.to_string(index=False, float_format=lambda x: f"{x:.6f}"))
print("OK: replay logs saved and IPS drop rates match Day 6")