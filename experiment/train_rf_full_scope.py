from time import perf_counter

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import RandomForestClassifier

from training_protocol import ROOT, read_training_split, select_protocol

seed = 42
protocol, settings = select_protocol()
prep = joblib.load(ROOT / "data" / settings["preprocessing"])
assert prep["dataset"] == settings["dataset"]
features = prep["features"]
metadata_columns = ["source_file", "source_row", "Label", "target"]
record_id = ["source_file", "source_row"]

def load_split(split):
    rows = read_training_split(protocol, split, prep["split_sizes"][split])

    X = rows[features].to_numpy(dtype=np.float32)
    metadata = rows[metadata_columns].copy()
    print(f"{split}: X={X.shape}", flush=True)
    return X, metadata

X_train, train = load_split("train")
X_val, validation = load_split("validation")
results = ROOT / "results"
mlp_scores_path = results / f"{settings['mlp']}_validation.parquet"
mlp_validation = pd.read_parquet(mlp_scores_path, columns=metadata_columns)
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

checkpoints = ROOT / "checkpoints"
checkpoints.mkdir(exist_ok=True)
stem = settings["rf"]
model_path = checkpoints / f"{stem}.joblib"
joblib.dump({"model": model, "features": features}, model_path)

restored = joblib.load(model_path)["model"]
np.testing.assert_allclose(
    restored.predict_proba(X_val[:256]),
    model.predict_proba(X_val[:256]),
)
validation["p_attack"] = restored.predict_proba(X_val)[:, 1]
validation.to_parquet(results / f"{stem}_validation.parquet", index=False)

print(f"Seed={seed} | scikit-learn={sklearn.__version__}")
print(f"OK: model reloaded and {len(validation)} validation scores saved")
