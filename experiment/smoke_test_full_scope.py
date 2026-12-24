"""Check both Day 4 models on a small sample of the eight-file dataset."""

import duckdb
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier


def main():
    prep = joblib.load("data/mlp_preprocessing_full_scope.joblib")

    def load_sample(db, split, size):
        frame = db.execute("""
            SELECT * FROM read_parquet('data/cicids2017_full_scope_split.parquet')
            WHERE split = ?
            ORDER BY hash(source_file, source_row, 42), source_file, source_row
            LIMIT ?
        """, [split, size]).fetchdf()
        x = np.ascontiguousarray(frame[prep["features"]].to_numpy(dtype=np.float32))
        y = frame["target"].to_numpy()
        assert x.shape == (size, 77) and np.isfinite(x).all()
        assert set(y) == {0, 1}
        print(split, x.shape, "Benign", int((y == 0).sum()), "Attack", int((y == 1).sum()))
        return x, y

    with duckdb.connect(config={"threads": 4, "temp_directory": ""}) as db:
        x_train, y_train = load_sample(db, "train", 10_000)
        x_val, _ = load_sample(db, "validation", 2_000)

    mlp = MLPClassifier(hidden_layer_sizes=(128, 64, 32), random_state=np.random.RandomState(42))
    mlp_train = prep["scaler"].transform(x_train)
    for epoch in range(3):
        mlp.partial_fit(mlp_train, y_train, classes=[0, 1])
        assert np.isfinite(mlp.loss_)
        print("MLP epoch", epoch + 1, "loss", f"{mlp.loss_:.5f}")

    rf = RandomForestClassifier(
        n_estimators=30, max_depth=18, min_samples_leaf=2, random_state=42, n_jobs=4
    )
    rf.fit(x_train, y_train)
    for name, scores in [
        ("MLP", mlp.predict_proba(prep["scaler"].transform(x_val))[:, 1]),
        ("Random Forest", rf.predict_proba(x_val)[:, 1]),
    ]:
        assert scores.shape == (2_000,) and np.isfinite(scores).all()
        assert ((0 <= scores) & (scores <= 1)).all() and np.ptp(scores) > 0
        print(name, "OK", len(scores), "validation scores")


if __name__ == "__main__":
    main()
