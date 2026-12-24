import hashlib
import json
import platform
from pathlib import Path
from time import perf_counter_ns

import duckdb
import joblib
import numpy as np
import pandas as pd
import sklearn
from threadpoolctl import threadpool_limits

results_dir = Path("results")
config = json.loads(
    (results_dir / "day5_full_scope_locked_config.json").read_text(encoding="utf-8")
)
warmup = 100
trials = 1_000

sample = duckdb.execute("""
    SELECT *
    FROM read_parquet(?)
    WHERE split = 'test'
    ORDER BY hash(source_file, source_row, 42), source_file, source_row
    LIMIT ?
""", [config["dataset"], warmup + trials]).fetchdf()
assert len(sample) == warmup + trials

results = []
with threadpool_limits(limits=1):
    for name, settings in config["models"].items():
        checkpoint = Path(settings["checkpoint"])
        digest = hashlib.sha256(checkpoint.read_bytes()).hexdigest()
        if digest != settings["sha256"]:
            raise RuntimeError(f"Checkpoint SHA-256 mismatch: {checkpoint}")

        bundle = joblib.load(checkpoint)
        model = bundle["model"]
        X = np.ascontiguousarray(sample[bundle["features"]].to_numpy(dtype=np.float32))
        if "scaler" in bundle:
            X = bundle["scaler"].transform(X, copy=False)
        if name == "Random Forest":
            model.set_params(n_jobs=1, verbose=0)

        predict = model.predict_proba
        for i in range(warmup):
            predict(X[i:i + 1])

        elapsed_ns = np.empty(trials, dtype=np.int64)
        for i in range(trials):
            row = X[warmup + i:warmup + i + 1]
            start = perf_counter_ns()
            predict(row)
            elapsed_ns[i] = perf_counter_ns() - start

        p50_ms, p95_ms = np.percentile(elapsed_ns, [50, 95]) / 1_000_000
        results.append({
            "model": name,
            "batch_size": 1,
            "warmup": warmup,
            "trials": trials,
            "cpu_threads": 1,
            "sample_seed": 42,
            "timed_operation": "predict_proba",
            "p50_ms": p50_ms,
            "p95_ms": p95_ms,
            "processor": platform.processor() or platform.machine(),
            "scikit_learn": sklearn.__version__,
        })

table = pd.DataFrame(results)
output = results_dir / "day6_full_scope_inference_latency.csv"
table.to_csv(output, index=False)
columns = ["model", "batch_size", "trials", "p50_ms", "p95_ms"]
print(table[columns].to_string(index=False, float_format=lambda x: f"{x:.4f}"))
print(f"OK: inference latency saved to {output}")