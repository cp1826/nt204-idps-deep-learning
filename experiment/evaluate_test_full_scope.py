import json
from pathlib import Path

import duckdb
import matplotlib
import pandas as pd
from sklearn import metrics

from test_scoring import score_checkpoint, summarize_scores, verify_checkpoints

matplotlib.use("Agg")
import matplotlib.pyplot as plt

results = Path("results")
config = json.loads(
    (results / "day5_full_scope_locked_config.json").read_text(encoding="utf-8")
)

assert config["dataset"] == "data/cicids2017_full_scope_split.parquet"
assert config["threshold_selection_split"] == "validation"
assert config["decision_rule"] == "p_attack >= threshold"
assert set(config["models"]) == {"MLP", "Random Forest"}
verify_checkpoints(config, Path.cwd())
attack_labels = pd.read_csv(
    results / "day5_full_scope_validation_recall_by_label.csv", usecols=["label"]
)["label"].drop_duplicates().tolist()
assert len(attack_labels) == 14
test = duckdb.execute("""
    SELECT *
    FROM read_parquet(?)
    WHERE split = 'test'
    ORDER BY source_file, source_row
""", [config["dataset"]]).fetchdf()

metadata = test[["source_file", "source_row", "Label", "target"]]
assert not metadata.duplicated(["source_file", "source_row"]).any()
y = metadata["target"].to_numpy()
attack = y == 1
assert len(y) == 346_831 and int(attack.sum()) == 50_687
assert int((y == 0).sum()) == 296_144
assert metadata["source_file"].nunique() == 8
assert set(metadata.loc[attack, "Label"]).issubset(attack_labels)
print(
    f"Test: {len(y)} flows | Benign={(y == 0).sum()} | "
    f"Attack={attack.sum()} ({attack.mean():.2%})",
    flush=True,
)

summary = []
by_label = []
fig, ax = plt.subplots(figsize=(7, 5))

for name, settings in config["models"].items():
    checkpoint = Path(settings["checkpoint"])

    scores = score_checkpoint(test, checkpoint, name)
    model_summary, model_labels = summarize_scores(
        name, settings["thresholds"], metadata, scores, attack_labels
    )
    summary.extend(model_summary)
    by_label.extend(model_labels)
    precision_curve, recall_curve, _ = metrics.precision_recall_curve(y, scores)
    ax.plot(recall_curve, precision_curve, label=f"{name} | AP={model_summary[0]['AP']:.5f}")

    if name == "MLP":
        metadata.assign(p_attack=scores).to_parquet(
            results / "day6_full_scope_mlp_test.parquet", index=False
        )

assert len(summary) == 4 and len(by_label) == 56
table = pd.DataFrame(summary)
table.to_csv(results / "day6_full_scope_test_metrics.csv", index=False)
pd.DataFrame(by_label).to_csv(results / "day6_full_scope_test_recall_by_label.csv", index=False)

ax.set(xlabel="Recall", ylabel="Precision", title="Precision–Recall on test")
ax.legend()
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(results / "day6_full_scope_test_pr_curve.png", dpi=160)
plt.close(fig)

columns = ["model", "rule", "F1", "recall", "FPR", "ROC_AUC", "AP", "FP", "FN"]
print(table[columns].to_string(index=False, float_format=lambda x: f"{x:.6f}", formatters={"recall": "{:.4%}".format, "FPR": "{:.4%}".format}))
print("OK: test metrics, recall by label, PR curve and MLP scores saved")