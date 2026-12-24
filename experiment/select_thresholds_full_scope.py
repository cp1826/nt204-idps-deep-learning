"""Evaluate validation scores and save the locked thresholds for the eight-file experiment."""

import hashlib
import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_curve

from training_protocol import ROOT, select_protocol


def main():
    protocol, settings = select_protocol()
    results = ROOT / "results"
    dataset = f"data/{settings['dataset']}"
    prefix = settings["result_prefix"]
    ids = ["source_file", "source_row"]
    metadata = [*ids, "Label", "target"]

    attack_labels = [
        "Bot", "DDoS", "DoS GoldenEye", "DoS Hulk", "DoS Slowhttptest",
        "DoS slowloris", "FTP-Patator", "Heartbleed", "Infiltration",
        "PortScan", "SSH-Patator", "Web Attack - Brute Force",
        "Web Attack - Sql Injection", "Web Attack - XSS",
    ]
    rare = {"Heartbleed", "Infiltration", "Web Attack - Sql Injection"}

    with duckdb.connect(":memory:") as db:
        validation = db.execute("""
            SELECT source_file, source_row, Label, target
            FROM read_parquet(?)
            WHERE split = 'validation'
            ORDER BY source_file, source_row
        """, [str(ROOT / dataset)]).fetchdf()

    assert validation["source_file"].nunique() == (5 if protocol == "friday" else 8)
    assert validation["source_file"].str.contains("-Friday-").any() == (protocol != "friday")
    assert not validation.duplicated(ids).any()

    y = validation["target"].to_numpy()
    attack, benign = y == 1, y == 0
    n_attack, n_benign = int(attack.sum()), int(benign.sum())
    expected_counts = (36_200, 268_789) if protocol == "friday" else (50_701, 293_500)
    assert n_attack + n_benign == len(validation)
    assert (n_attack, n_benign) == expected_counts
    assert set(validation.loc[attack, "Label"]).issubset(attack_labels)
    max_fp = n_benign // 100

    primary = "Max F1"
    recall_rule = "Max recall @ FPR <= 1%"
    config = {
        "dataset": dataset,
        "threshold_selection_split": "validation",
        "validation_rows": len(validation),
        "decision_rule": "p_attack >= threshold",
        "primary_threshold_rule": primary,
        "models": {},
    }
    if protocol == "grouped":
        config["demo"] = {
            "model": "MLP",
            "threshold_rule": primary,
            "IDS": {"above_or_at_threshold": "Alert and Allow", "below_threshold": "Allow"},
            "IPS": {"above_or_at_threshold": "Drop", "below_threshold": "Allow"},
        }
    else:
        config["protocol"] = protocol

    metrics, by_label = [], []
    for name, stem in {
        "MLP": settings["mlp"],
        "Random Forest": settings["rf"],
    }.items():
        scores_path = results / f"{stem}_validation.parquet"
        checkpoint = Path("checkpoints") / f"{stem}.joblib"
        scores = pd.read_parquet(scores_path).sort_values(ids).reset_index(drop=True)
        pd.testing.assert_frame_equal(scores[metadata], validation)

        p = scores["p_attack"].to_numpy(dtype=float)
        assert np.isfinite(p).all() and ((p >= 0) & (p <= 1)).all()
        ap = average_precision_score(y, p)

        fpr, recall, thresholds = roc_curve(y, p, drop_intermediate=False)
        fp_count = np.rint(fpr * n_benign).astype(int)
        tp_count = np.rint(recall * n_attack).astype(int)
        f1 = 2 * tp_count / (n_attack + tp_count + fp_count)
        eligible = np.flatnonzero(fp_count <= max_fp)

        # ROC thresholds are in descending order, so argmax keeps the highest tie.
        selected = {
            primary: float(thresholds[np.argmax(f1)]),
            recall_rule: float(thresholds[eligible[np.argmax(tp_count[eligible])]]),
        }
        assert all(np.isfinite(threshold) for threshold in selected.values())

        with (ROOT / checkpoint).open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        config["models"][name] = {
            "checkpoint": checkpoint.as_posix(),
            "sha256": digest,
            "validation_scores": scores_path.relative_to(ROOT).as_posix(),
            "thresholds": selected,
        }

        for rule, threshold in {"Threshold 0.50": 0.5, **selected}.items():
            flagged = p >= threshold
            tp = int((flagged & attack).sum())
            fp = int((flagged & benign).sum())
            if rule == recall_rule:
                assert fp <= max_fp

            metrics.append({
                "model": name, "rule": rule, "threshold": threshold,
                "F1": 2 * tp / (n_attack + tp + fp),
                "recall": tp / n_attack, "FPR": fp / n_benign, "AP": ap,
                "TP": tp, "FP": fp, "FN": n_attack - tp, "TN": n_benign - fp,
            })

            for label in attack_labels:
                mask = attack & validation["Label"].eq(label).to_numpy()
                count = int(mask.sum())
                detected = int((flagged & mask).sum())
                by_label.append({
                    "model": name, "rule": rule, "label": label,
                    "detected": detected, "flows": count,
                    "recall": detected / count if count else "N/A (0 mẫu)",
                    "note": "Chỉ mang tính minh họa vì cỡ mẫu nhỏ" if label in rare else "",
                })

    table = pd.DataFrame(metrics)
    table.to_csv(results / f"{prefix}_validation_metrics.csv", index=False)
    pd.DataFrame(by_label).to_csv(
        results / f"{prefix}_validation_recall_by_label.csv",
        index=False, encoding="utf-8-sig",
    )
    lock_path = results / f"{prefix}_locked_config.json"
    lock_path.write_text(
        json.dumps(config, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )

    print(f"Validation: {len(validation)} flows | Benign={n_benign} | Attack={n_attack}")
    print(f"FPR budget: {max_fp} false positives")
    columns = ["model", "rule", "threshold", "F1", "recall", "FPR", "AP", "FP", "FN"]
    print(table[columns].to_string(index=False, formatters={
        "threshold": "{:.10f}".format, "F1": "{:.6f}".format,
        "recall": "{:.4%}".format, "FPR": "{:.4%}".format, "AP": "{:.6f}".format,
    }))
    print(f"OK: locked validation thresholds and checkpoint hashes in {lock_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
