import csv
import json
from pathlib import Path


def decide(p_attack, threshold, mode):
    flagged = p_attack >= threshold
    if mode == "IDS":
        return flagged, "Allow"
    if mode == "IPS":
        return False, "Drop" if flagged else "Allow"
    raise ValueError(f"Unknown mode: {mode}")


if __name__ == "__main__":
    results = Path("results")
    config = json.loads(
        (results / "day5_locked_config.json").read_text(encoding="utf-8")
    )
    demo = config["demo"]
    threshold = config["models"][demo["model"]]["thresholds"][demo["threshold_rule"]]

    with (results / "day6_mlp_error_examples.csv").open(
        encoding="utf-8", newline=""
    ) as file:
        benign = next(
            row for row in csv.DictReader(file)
            if row["source_file"] == "DoS-Wednesday" and row["source_row"] == "363055"
        )
    assert benign["target"] == "0"

    cases = [
        ("Below threshold", threshold - 0.01, False, "Allow"),
        ("At threshold", threshold, True, "Drop"),
        ("Above threshold", threshold + 0.01, True, "Drop"),
        ("Benign flow 363055", float(benign["p_attack"]), True, "Drop"),
    ]

    print(f"Threshold: {threshold}")
    for name, score, expected_alert, expected_ips_action in cases:
        ids = decide(score, threshold, "IDS")
        ips = decide(score, threshold, "IPS")
        assert ids == (expected_alert, "Allow"), (name, ids)
        assert ips == (False, expected_ips_action), (name, ips)
        print(f"{name:20} | score={score:.9f} | IDS alert={ids[0]}, {ids[1]} | IPS {ips[1]}")

    print("OK: 4 replay cases verified")