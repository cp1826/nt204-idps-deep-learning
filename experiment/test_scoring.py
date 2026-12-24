"""Score saved models using thresholds that were selected on validation."""

import hashlib

import joblib
import numpy as np
from sklearn import metrics


RARE_LABELS = {"Heartbleed", "Infiltration", "Web Attack - Sql Injection"}


def verify_checkpoints(config, root):
    for settings in config["models"].values():
        checkpoint = root / settings["checkpoint"]
        if hashlib.sha256(checkpoint.read_bytes()).hexdigest() != settings["sha256"]:
            raise RuntimeError(f"Checkpoint SHA-256 mismatch: {checkpoint}")


def score_checkpoint(test, checkpoint, model_name):
    bundle = joblib.load(checkpoint)
    model = bundle["model"]
    features = test[bundle["features"]].to_numpy(dtype=np.float32)
    if "scaler" in bundle:
        features = bundle["scaler"].transform(np.ascontiguousarray(features), copy=False)
    if model_name == "Random Forest":
        model.verbose = 0

    positive_class = list(model.classes_).index(1)
    scores = model.predict_proba(features)[:, positive_class]
    assert scores.shape == (len(test),)
    assert np.isfinite(scores).all() and ((0 <= scores) & (scores <= 1)).all()
    return scores


def summarize_scores(name, thresholds, metadata, scores, attack_labels):
    y = metadata["target"].to_numpy()
    attack = y == 1
    auc = metrics.roc_auc_score(y, scores)
    ap = metrics.average_precision_score(y, scores)
    summary, by_label = [], []
    for rule, threshold in thresholds.items():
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
        for label in attack_labels:
            mask = attack & metadata["Label"].eq(label).to_numpy()
            detected = int(flagged[mask].sum())
            count = int(mask.sum())
            by_label.append({
                "model": name, "rule": rule, "threshold": threshold,
                "label": label, "flows": count, "detected": detected,
                "missed": count - detected, "recall": detected / count if count else "N/A (0 mẫu)",
                "note": "Chỉ minh họa vì cỡ mẫu nhỏ" if label in RARE_LABELS else "",
            })
    return summary, by_label
