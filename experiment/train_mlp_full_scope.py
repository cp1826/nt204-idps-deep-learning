from copy import deepcopy
from time import perf_counter

import joblib
import numpy as np
import sklearn
from sklearn.metrics import log_loss
from sklearn.neural_network import MLPClassifier

from training_protocol import ROOT, read_training_split, select_protocol

seed = 42
max_epochs = 20
patience = 3
protocol, settings = select_protocol()
prep = joblib.load(ROOT / "data" / settings["preprocessing"])
assert prep["dataset"] == settings["dataset"]

def load_split(split):
    rows = read_training_split(protocol, split, prep["split_sizes"][split])

    X = np.ascontiguousarray(rows[prep["features"]].to_numpy(dtype=np.float32))
    X = prep["scaler"].transform(X, copy=False)
    metadata = rows[["source_file", "source_row", "Label", "target"]].copy()
    print(f"{split}: X={X.shape}", flush=True)
    return X, metadata

X_train, train = load_split("train")
X_val, validation = load_split("validation")
model = MLPClassifier(
    hidden_layer_sizes=(128, 64, 32),
    random_state=np.random.RandomState(seed),
)
best_loss = float("inf")
best_epoch = 0
start = perf_counter()

for epoch in range(1, max_epochs + 1):
    model.partial_fit(X_train, train["target"], classes=[0, 1])
    scores = model.predict_proba(X_val)[:, 1]
    val_loss = log_loss(validation["target"], scores)
    print(f"Epoch {epoch:02d} | train={model.loss_:.5f} | validation={val_loss:.5f}",
          flush=True)

    if val_loss < best_loss:
        best_loss = val_loss
        best_epoch = epoch
        best_model = deepcopy(model)

    if epoch - best_epoch >= patience:
        break

checkpoints = ROOT / "checkpoints"
results = ROOT / "results"
checkpoints.mkdir(exist_ok=True)
results.mkdir(exist_ok=True)
stem = settings["mlp"]
model_path = checkpoints / f"{stem}.joblib"
joblib.dump({"model": best_model, **prep}, model_path)

restored = joblib.load(model_path)["model"]
np.testing.assert_allclose(
    restored.predict_proba(X_val[:256]),
    best_model.predict_proba(X_val[:256]),
)

validation["p_attack"] = restored.predict_proba(X_val)[:, 1]
validation.to_parquet(results / f"{stem}_validation.parquet", index=False)
print(f"Best epoch={best_epoch} | validation log loss={best_loss:.5f}")
print(f"Seed={seed} | scikit-learn={sklearn.__version__} | elapsed={perf_counter() - start:.1f}s")
print("OK: model reloaded and validation scores saved")
