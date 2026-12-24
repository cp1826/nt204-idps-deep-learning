"""Score the locked Friday and DoS/DDoS runs and compare them with Day 6."""

import argparse
import json

import duckdb
import pandas as pd

from test_scoring import score_checkpoint, summarize_scores, verify_checkpoints
from training_protocol import DOS_DDOS_LABELS, PROTOCOLS, ROOT


FRIDAY_LABELS = ("DDoS", "Bot", "PortScan")
FRIDAY_FILES = {
    "DDoS-Friday-no-metadata.parquet", "Botnet-Friday-no-metadata.parquet",
    "Portscan-Friday-no-metadata.parquet",
}
METADATA = ["source_file", "source_row", "Label", "target"]
RULES = {"Max F1", "Max recall @ FPR <= 1%"}


def compare_with_day6(protocol, table, labels, baseline, baseline_labels):
    base_metrics = baseline.set_index(["model", "rule"])
    if protocol == "friday":
        groups = {label: (label,) for label in FRIDAY_LABELS}
    else:
        all_attack_labels = sorted(baseline_labels["label"].unique())
        groups = {
            "All Attack": all_attack_labels,
            "DoS/DDoS": DOS_DDOS_LABELS,
            "Other Attack": [label for label in all_attack_labels if label not in DOS_DDOS_LABELS],
        }

    comparison = []
    for row in table.itertuples(index=False):
        same_model_rule = labels["model"].eq(row.model) & labels["rule"].eq(row.rule)
        current_labels = labels.loc[same_model_rule]
        old_labels = baseline_labels.loc[
            baseline_labels["model"].eq(row.model) & baseline_labels["rule"].eq(row.rule)
        ]
        old_metrics = base_metrics.loc[row.model, row.rule]
        counts = [("Benign", "FPR", int(old_metrics["FP"]), int(old_metrics["TN"] + old_metrics["FP"]),
                   row.FP, row.TN + row.FP)]
        for group, names in groups.items():
            old = old_labels.loc[old_labels["label"].isin(names)]
            new = current_labels.loc[current_labels["label"].isin(names)]
            assert set(old["label"]) == set(new["label"]) == set(names)
            counts.append((group, "recall", int(old["detected"].sum()), int(old["flows"].sum()),
                           int(new["detected"].sum()), int(new["flows"].sum())))

        for group, metric, old_positive, old_total, new_positive, new_total in counts:
            if protocol == "dos-ablation":
                assert old_total == new_total
            old_rate, new_rate = old_positive / old_total, new_positive / new_total
            comparison.append({
                "model": row.model, "rule": row.rule, "group": group, "metric": metric,
                "day6_numerator": old_positive, "day6_denominator": old_total, "day6_rate": old_rate,
                "day8_numerator": new_positive, "day8_denominator": new_total, "day8_rate": new_rate,
                "delta_percentage_points": 100 * (new_rate - old_rate),
            })
    return pd.DataFrame(comparison)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--protocol", choices=("friday", "dos-ablation"), required=True)
    protocol = parser.parse_args().protocol
    settings = PROTOCOLS[protocol]
    prefix = settings["result_prefix"]
    results = ROOT / "results"
    lock = json.loads((results / f"{prefix}_locked_config.json").read_text(encoding="utf-8"))
    assert lock["protocol"] == protocol
    assert lock["dataset"] == f"data/{settings['dataset']}"
    assert lock["threshold_selection_split"] == "validation"
    assert lock["decision_rule"] == "p_attack >= threshold"
    assert lock["primary_threshold_rule"] == "Max F1"
    assert set(lock["models"]) == {"MLP", "Random Forest"}
    for name, model_key in [("MLP", "mlp"), ("Random Forest", "rf")]:
        model = lock["models"][name]
        assert model["checkpoint"] == f"checkpoints/{settings[model_key]}.joblib"
        assert set(model["thresholds"]) == RULES
    verify_checkpoints(lock, ROOT)

    test = duckdb.execute("""
        SELECT * FROM read_parquet(?) WHERE split = 'test' ORDER BY source_file, source_row
    """, [str(ROOT / lock["dataset"])]).fetchdf()
    metadata = test[METADATA]
    assert not metadata.duplicated(METADATA[:2]).any()
    n_benign = int(metadata["target"].eq(0).sum())
    n_attack = int(metadata["target"].eq(1).sum())
    baseline = pd.read_csv(results / "day6_full_scope_test_metrics.csv")
    baseline_labels = pd.read_csv(results / "day6_full_scope_test_recall_by_label.csv")
    if protocol == "friday":
        assert set(metadata["source_file"]) == FRIDAY_FILES
        assert (len(test), n_benign, n_attack) == (516_824, 385_417, 131_407)
        attack_labels = FRIDAY_LABELS
    else:
        baseline_metadata = pd.read_parquet(results / "day6_full_scope_mlp_test.parquet", columns=METADATA)
        pd.testing.assert_frame_equal(metadata, baseline_metadata)
        assert (len(test), n_benign, n_attack) == (346_831, 296_144, 50_687)
        attack_labels = sorted(baseline_labels["label"].unique())
    assert set(metadata.loc[metadata["target"].eq(1), "Label"]) == set(attack_labels)
    print(f"Protocol: {protocol} | Test: {len(test)} flows | Benign={n_benign} | Attack={n_attack}", flush=True)

    metric_rows, label_rows = [], []
    for name, model in lock["models"].items():
        scores = score_checkpoint(test, ROOT / model["checkpoint"], name)
        summary, by_label = summarize_scores(name, model["thresholds"], metadata, scores, attack_labels)
        metric_rows.extend(summary)
        label_rows.extend(by_label)

    table, labels = pd.DataFrame(metric_rows), pd.DataFrame(label_rows)
    comparison = compare_with_day6(protocol, table, labels, baseline, baseline_labels)
    table.to_csv(results / f"{prefix}_test_metrics.csv", index=False)
    labels.to_csv(results / f"{prefix}_test_recall_by_label.csv", index=False, encoding="utf-8-sig")
    comparison.to_csv(results / f"{prefix}_test_comparison.csv", index=False)

    columns = ["model", "rule", "F1", "recall", "FPR", "AP", "FP", "FN"]
    print(table[columns].to_string(index=False, formatters={
        "F1": "{:.6f}".format, "recall": "{:.4%}".format, "FPR": "{:.4%}".format,
        "AP": "{:.6f}".format,
    }))
    print("\nComparison with grouped test (Day 6), Max F1:")
    columns = ["model", "group", "metric", "day6_numerator", "day6_denominator", "day6_rate",
               "day8_numerator", "day8_denominator", "day8_rate", "delta_percentage_points"]
    print(comparison.loc[comparison["rule"].eq("Max F1"), columns].to_string(index=False, formatters={
        "day6_rate": "{:.4%}".format, "day8_rate": "{:.4%}".format,
        "delta_percentage_points": "{:+.4f}".format,
    }))
    print(f"OK: test metrics, recall by label and comparison saved as results/{prefix}_test_*")


if __name__ == "__main__":
    main()
