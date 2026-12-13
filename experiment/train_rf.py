from pathlib import Path
from time import perf_counter

import duckdb
import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import RandomForestClassifier

seed = 42
features = joblib.load("data/mlp_preprocessing.joblib")["features"]
metadata_columns = ["source_file", "source_row", "Label", "target"]
record_id = ["source_file", "source_row"]

def load_split(split):
    rows = duckdb.execute("""
        SELECT *
        FROM read_parquet('data/cicids2017_scope_split.parquet')
        WHERE split = ?
    """, [split]).fetchdf()

    X = rows[features].to_numpy(dtype=np.float32)
    metadata = rows[metadata_columns].copy()
    print(f"{split}: X={X.shape}", flush=True)
    return X, metadata

X_train, train = load_split("train")
X_val, validation = load_split("validation")
assert X_train.shape == (884_990, 77)
assert X_val.shape == (189_845, 77)

mlp_validation = pd.read_parquet(
    "results/day4_mlp_validation.parquet", columns=metadata_columns
)
pd.testing.assert_frame_equal(
    validation.sort_values(record_id).reset_index(drop=True),
    mlp_validation.sort_values(record_id).reset_index(drop=True),
)
print("OK: validation records match MLP", flush=True)

model = RandomForestClassifier(
    n_estimators=30,
    max_depth=18,
    min_samples_leaf=2,
    random_state=seed,
    n_jobs=4,
    verbose=1,
)

start = perf_counter()
model.fit(X_train, train["target"])
print(f"Training time={perf_counter() - start:.1f}s", flush=True)

Path("checkpoints").mkdir(exist_ok=True)
model_path = "checkpoints/day4_rf.joblib"
joblib.dump({"model": model, "features": features}, model_path)

restored = joblib.load(model_path)["model"]
np.testing.assert_allclose(
    restored.predict_proba(X_val[:256]),
    model.predict_proba(X_val[:256]),
)
validation["p_attack"] = restored.predict_proba(X_val)[:, 1]
validation.to_parquet("results/day4_rf_validation.parquet", index=False)

print(f"Seed={seed} | scikit-learn={sklearn.__version__}")
print(f"OK: model reloaded and {len(validation)} validation scores saved")