"""Check and replay the locked MLP scores for the eight-file experiment."""

import argparse
import json
from pathlib import Path
from time import perf_counter_ns

import numpy as np
import pandas as pd

RESULTS = Path("results")
RECORD_ID = ["source_file", "source_row"]


def decide(p_attack, threshold, mode):
    flagged = p_attack >= threshold
    if mode == "IDS":
        return flagged, "Allow"
    if mode == "IPS":
        return False, "Drop" if flagged else "Allow"
    raise ValueError(f"Unknown mode: {mode}")


def verify_cases(flows, threshold):
    examples = pd.read_csv(RESULTS / "day6_full_scope_mlp_error_examples.csv")
    false_positive = examples.loc[examples["example"].eq("FP highest score")]
    assert len(false_positive) == 1
    example = false_positive.iloc[0]
    source_file, source_row = example[RECORD_ID]
    matching_flow = flows.loc[
        flows["source_file"].eq(source_file) & flows["source_row"].eq(source_row)
    ]
    assert len(matching_flow) == 1
    benign = matching_flow.iloc[0]
    assert benign["target"] == 0 and benign["Label"] == "Benign"

    cases = [
        ("Below threshold", threshold / 2, False, "Allow"),
        ("At threshold", threshold, True, "Drop"),
        ("Above threshold", (1 + threshold) / 2, True, "Drop"),
        (f"Benign {source_file}:{source_row}", float(benign["p_attack"]), True, "Drop"),
    ]
    print(f"Locked MLP Max F1 threshold: {threshold:.17g}")
    for name, score, alert, action in cases:
        ids = decide(score, threshold, "IDS")
        ips = decide(score, threshold, "IPS")
        assert ids == (alert, "Allow"), (name, ids)
        assert ips == (False, action), (name, ips)
        print(f"{name} | score={score:.17g} | IDS alert={ids[0]}, {ids[1]} | IPS {ips[1]}")
    print("OK: 4 replay cases verified")


def replay(flows, scores, threshold, mode):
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
    # Ground-truth labels are used here to score the recorded decisions.
    attack = log["target"].eq(1)
    dropped = log["action"].eq("Drop")
    summary = {
        "mode": mode,
        "flows": len(log),
        "alerts": int(log["alert"].sum()),
        "drops": int(dropped.sum()),
        "attack_drops": int((dropped & attack).sum()),
        "benign_drops": int((dropped & ~attack).sum()),
        "attack_drop_rate": dropped[attack].mean(),
        "benign_drop_rate": dropped[~attack].mean(),
        "p95_decision_us": np.percentile(decision_ns, 95) / 1_000,
    }
    return log, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true", help="Check the four demo cases.")
    args = parser.parse_args()

    config = json.loads((RESULTS / "day5_full_scope_locked_config.json").read_text(encoding="utf-8"))
    demo = config["demo"]
    assert config["decision_rule"] == "p_attack >= threshold"
    assert demo["model"] == "MLP" and demo["threshold_rule"] == "Max F1"
    threshold = config["models"][demo["model"]]["thresholds"][demo["threshold_rule"]]
    assert 0 < threshold < 1

    flows = pd.read_parquet(RESULTS / "day6_full_scope_mlp_test.parquet")
    flows = flows.sort_values(RECORD_ID, ignore_index=True)
    assert not flows.duplicated(RECORD_ID).any()
    scores = flows["p_attack"].astype(float)
    assert scores.between(0, 1).all()
    verify_cases(flows, threshold)
    if args.check_only:
        return

    metrics = pd.read_csv(RESULTS / "day6_full_scope_test_metrics.csv")
    candidates = metrics.loc[
        metrics["model"].eq(demo["model"]) & metrics["rule"].eq(demo["threshold_rule"])
    ]
    assert len(candidates) == 1
    reference = candidates.iloc[0]
    np.testing.assert_allclose(reference["threshold"], threshold, rtol=0, atol=1e-15)
    assert flows["target"].eq(1).sum() == reference["TP"] + reference["FN"]
    assert flows["target"].eq(0).sum() == reference["TN"] + reference["FP"]
    assert len(flows) == reference[["TN", "FP", "FN", "TP"]].sum()

    points = scores.tolist()
    ids_log, ids = replay(flows, points, threshold, "IDS")
    ips_log, ips = replay(flows, points, threshold, "IPS")
    assert ids_log["action"].eq("Allow").all()
    assert ips["alerts"] == 0
    np.testing.assert_array_equal(ids_log["alert"], ips_log["action"].eq("Drop"))
    assert ips["attack_drops"] == reference["TP"]
    assert ips["benign_drops"] == reference["FP"]
    np.testing.assert_allclose(
        [ips["attack_drop_rate"], ips["benign_drop_rate"]],
        [reference["recall"], reference["FPR"]],
        rtol=0,
        atol=1e-12,
    )

    ids_log.to_parquet(RESULTS / "day7_full_scope_ids_log.parquet", index=False)
    ips_log.to_parquet(RESULTS / "day7_full_scope_ips_log.parquet", index=False)
    summary = pd.DataFrame([ids, ips])
    summary.to_csv(RESULTS / "day7_full_scope_replay_summary.csv", index=False)
    print(summary.to_string(index=False, formatters={
        "attack_drop_rate": "{:.4%}".format,
        "benign_drop_rate": "{:.4%}".format,
        "p95_decision_us": "{:.3f}".format,
    }))
    print("OK: replay logs saved and IPS drop rates match Day 6")


if __name__ == "__main__":
    main()
