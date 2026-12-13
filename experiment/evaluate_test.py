import hashlib
import json
from pathlib import Path

import duckdb
import joblib
import matplotlib
import numpy as np
import pandas as pd
from sklearn import metrics

matplotlib.use("Agg")
import matplotlib.pyplot as plt

results = Path("results")
config = json.loads(
    (results / "day5_locked_config.json").read_text(encoding="utf-8")
)

test = duckdb.sql("""
    SELECT *
    FROM read_parquet('data/cicids2017_scope_split.parquet')
    WHERE split = 'test'
    ORDER BY source_file, source_row
""").fetchdf()

metadata = test[["source_file", "source_row", "Label", "target"]]
assert not metadata.duplicated(["source_file", "source_row"]).any()
y = metadata["target"].to_numpy()
attack = y == 1
assert len(y) == 190_130 and int(attack.sum()) == 48_677
assert int((y == 0).sum()) == 141_453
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
    digest = hashlib.sha256(checkpoint.read_bytes()).hexdigest()
    if digest != settings["sha256"]:
        raise RuntimeError(f"Checkpoint SHA-256 mismatch: {checkpoint}")

    bundle = joblib.load(checkpoint)
    model = bundle["model"]
    X = test[bundle["features"]].to_numpy(dtype=np.float32)
    if "scaler" in bundle:
        X = bundle["scaler"].transform(np.ascontiguousarray(X), copy=False)
    if name == "Random Forest":
        model.verbose = 0

    positive_class = list(model.classes_).index(1)
    scores = model.predict_proba(X)[:, positive_class]
    assert scores.shape == y.shape
    assert np.isfinite(scores).all() and ((0 <= scores) & (scores <= 1)).all()

    auc = metrics.roc_auc_score(y, scores)
    ap = metrics.average_precision_score(y, scores)
    precision_curve, recall_curve, _ = metrics.precision_recall_curve(y, scores)
    ax.plot(recall_curve, precision_curve, label=f"{name} | AP={ap:.5f}")

    for rule, threshold in settings["thresholds"].items():
        flagged = scores >= threshold
        tn, fp, fn, tp = metrics.confusion_matrix(y, flagged, labels=[0, 1]).ravel()
        assert tn + fp + fn + tp == len(y)

        summary.append({
            "model": name, "rule": rule, "threshold": threshold,
            "TN": tn, "FP": fp, "FN": fn, "TP": tp,
            "precision": metrics.precision_score(y, flagged, zero_division=0),
            "recall": tp / (tp + fn),
            "F1": metrics.f1_score(y, flagged),
            "FPR": fp / (fp + tn),
            "ROC_AUC": auc, "AP": ap,
        })

        for label in sorted(metadata.loc[attack, "Label"].unique()):
            mask = attack & metadata["Label"].eq(label).to_numpy()
            detected = int(flagged[mask].sum())
            count = int(mask.sum())
            by_label.append({
                "model": name, "rule": rule, "threshold": threshold,
                "label": label, "flows": count, "detected": detected,
                "missed": count - detected, "recall": detected / count,
            })

    if name == "MLP":
        metadata.assign(p_attack=scores).to_parquet(
            results / "day6_mlp_test.parquet", index=False
        )

table = pd.DataFrame(summary)
table.to_csv(results / "day6_test_metrics.csv", index=False)
pd.DataFrame(by_label).to_csv(results / "day6_test_recall_by_label.csv", index=False)

ax.set(xlabel="Recall", ylabel="Precision", title="Precision–Recall on test")
ax.legend()
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(results / "day6_test_pr_curve.png", dpi=160)
plt.close(fig)

columns = ["model", "rule", "F1", "FPR", "ROC_AUC", "AP", "FP", "FN"]
print(table[columns].to_string(index=False, float_format=lambda x: f"{x:.6f}"))
print("OK: test metrics, recall by label, PR curve and MLP scores saved")