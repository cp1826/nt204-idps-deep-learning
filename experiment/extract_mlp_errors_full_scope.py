"""Extract four MLP error examples at the locked Max F1 threshold."""

import json
from pathlib import Path

import duckdb
import pandas as pd


def main():
    results = Path("results")
    lock = json.loads((results / "day5_full_scope_locked_config.json").read_text(encoding="utf-8"))
    rule = lock["primary_threshold_rule"]
    threshold = lock["models"]["MLP"]["thresholds"][rule]

    ids = ["source_file", "source_row"]
    scores = pd.read_parquet(results / "day6_full_scope_mlp_test.parquet")
    assert len(scores) == 346_831 and not scores.duplicated(ids).any()

    attack = scores["target"].eq(1)
    flagged = scores["p_attack"].ge(threshold)
    fp = scores.loc[~attack & flagged].copy()
    fn = scores.loc[attack & ~flagged].copy()

    metrics = pd.read_csv(results / "day6_full_scope_test_metrics.csv")
    reference = metrics.loc[metrics["model"].eq("MLP") & metrics["rule"].eq(rule)]
    assert len(reference) == 1
    assert (len(fp), len(fn)) == (int(reference.iloc[0]["FP"]), int(reference.iloc[0]["FN"]))

    misses_by_label = (
        scores.loc[attack].assign(missed=~flagged[attack])
        .groupby("Label", as_index=False)
        .agg(flows=("target", "size"), missed=("missed", "sum"))
        .sort_values(["missed", "Label"], ascending=[False, True])
    )
    top_label = misses_by_label.iloc[0]["Label"]

    def pick(frame, example, highest):
        return (
            frame.sort_values(["p_attack", *ids], ascending=[not highest, True, True])
            .head(1).assign(example=example)
        )

    cases = pd.concat([
        pick(fp, "FP closest to threshold", highest=False),
        pick(fp, "FP highest score", highest=True),
        pick(fn.loc[fn["Label"].eq(top_label)], "FN closest to threshold in top missed label", highest=True),
        pick(fn, "FN lowest score", highest=False),
    ], ignore_index=True)
    cases["case_order"] = range(1, len(cases) + 1)
    cases["threshold"] = threshold
    cases["score_minus_threshold"] = cases["p_attack"].astype(float) - threshold

    with duckdb.connect(":memory:") as db:
        db.register("selected_cases", cases)
        examples = db.execute("""
            SELECT c.*, t."Flow Duration", t."Total Fwd Packets",
                   t."Total Backward Packets", t."Flow Bytes/s", t."Flow Packets/s"
            FROM selected_cases AS c
            JOIN read_parquet(?) AS t USING (source_file, source_row)
            WHERE t.split = 'test' AND c.Label = t.Label AND c.target = t.target
            ORDER BY c.case_order
        """, [lock["dataset"]]).fetchdf()

    assert len(examples) == 4
    output = results / "day6_full_scope_mlp_error_examples.csv"
    examples.to_csv(output, index=False, encoding="utf-8-sig")

    print(f"MLP {rule} | threshold={threshold:.17g} | FP={len(fp)} | FN={len(fn)}")
    print("\nTop 5 attack labels by missed flows:")
    print(misses_by_label.head(5).to_string(index=False))
    print("\nSelected examples:")
    columns = ["example", "source_file", "source_row", "Label", "p_attack", "score_minus_threshold"]
    print(examples[columns].to_string(index=False, float_format=lambda x: f"{x:.9f}"))
    print(f"OK: four MLP error examples saved to {output}")


if __name__ == "__main__":
    main()
