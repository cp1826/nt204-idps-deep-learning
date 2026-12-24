import csv
import json
from multiprocessing import get_context
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
import joblib
import numpy as np
import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.parquet as pq
from sklearn.preprocessing import StandardScaler


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATASET = DATA / "cicids2017_full_scope_split.parquet"
PREPROCESSING = DATA / "mlp_preprocessing_full_scope.joblib"
CLIPPING_LOG = ROOT / "report" / "Ngay_03_full_scope_clipping.csv"
SEED = 42
BATCH_SIZE = 65_536
UPPER_PERCENTILE = 0.999
LENGTH_FEATURES = ("Fwd Header Length", "Bwd Header Length", "Fwd Seg Size Min")
SPLITS = ("train", "validation", "test")


def column(name):
    return '"' + name.replace('"', '""') + '"'


def prepare_partitions(db, features):
    feature_sql = ", ".join(map(column, features))
    db.execute(f"""
        CREATE TEMP TABLE conflicts AS
        WITH repeated AS (
            SELECT hash({feature_sql}) AS fingerprint
            FROM source
            GROUP BY fingerprint
            HAVING count(*) > 1
        )
        SELECT {feature_sql}
        FROM source
        WHERE hash({feature_sql}) IN (SELECT fingerprint FROM repeated)
        GROUP BY {feature_sql}
        HAVING min(Label = 'Benign') <> max(Label = 'Benign')
    """)
    db.execute(f"""
        CREATE TEMP TABLE initial_partitions AS
        WITH grouped AS (
            SELECT {feature_sql},
                CASE
                    WHEN Label LIKE 'Web Attack%Brute Force' THEN 'Web Attack - Brute Force'
                    WHEN Label LIKE 'Web Attack%Sql Injection' THEN 'Web Attack - Sql Injection'
                    WHEN Label LIKE 'Web Attack%XSS' THEN 'Web Attack - XSS'
                    ELSE Label
                END AS Label,
                (Label <> 'Benign')::UTINYINT AS target,
                parse_filename(filename) AS source_file,
                file_row_number AS source_row,
                hash({feature_sql}) AS group_id
            FROM source ANTI JOIN conflicts USING ({feature_sql})
        ), bucketed AS (
            SELECT *, hash(group_id, {SEED}) % 10000 AS bucket FROM grouped
        )
        SELECT * EXCLUDE (bucket),
            CASE WHEN bucket < 7000 THEN 'train'
                 WHEN bucket < 8500 THEN 'validation'
                 ELSE 'test' END AS split
        FROM bucketed
    """)
    db.execute("""
        CREATE TEMP TABLE excluded (source_file VARCHAR, source_row BIGINT);
        CREATE TEMP VIEW partitioned AS
        SELECT initial_partitions.* FROM initial_partitions
        ANTI JOIN excluded USING (source_file, source_row)
    """)


def clipping_plan(db):
    bounds = {}
    for feature in LENGTH_FEATURES:
        field = column(feature)
        [(upper,)] = db.execute(f"""
            SELECT quantile_disc({field}, ?)
            FROM partitioned WHERE split = 'train' AND {field} >= 0
        """, [UPPER_PERCENTILE]).fetchall()
        if upper is None:
            raise ValueError(f"No nonnegative training values for {feature}")
        bounds[feature] = {"lower": 0, "upper": int(upper)}
    bounds["Flow Duration"] = {"lower": 0, "upper": None}

    expressions = {}
    for feature, limits in bounds.items():
        field = column(feature)
        lower, upper = limits["lower"], limits["upper"]
        upper_case = f"WHEN {field} > {upper} THEN {upper}" if upper is not None else ""
        expressions[feature] = f"CASE WHEN {field} < {lower} THEN {lower} {upper_case} ELSE {field} END"
    return bounds, expressions


def write_clipping_log(db, path, bounds, expressions):
    aggregates = []
    for feature, limits in bounds.items():
        field = column(feature)
        upper = limits["upper"]
        above = f"count(*) FILTER (WHERE {field} > {upper})" if upper is not None else "0"
        clipped = expressions[feature]
        aggregates.extend([
            f"min({field})", f"max({field})",
            f"count(*) FILTER (WHERE {field} < {limits['lower']})", above,
            f"min({clipped})", f"max({clipped})",
        ])
    rows = db.execute(f"""
        SELECT split, source_file, Label, count(*), {', '.join(aggregates)}
        FROM partitioned
        GROUP BY split, source_file, Label
        ORDER BY split, source_file, Label
    """).fetchall()
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow([
            "split", "source_file", "label", "feature", "rows", "lower", "upper",
            "min_before", "max_before", "below_lower", "above_upper", "changed_rows",
            "min_after", "max_after",
        ])
        for split, source, label, count, *stats in rows:
            for index, (feature, limits) in enumerate(bounds.items()):
                start = index * 6
                min_before, max_before, low, high, min_after, max_after = stats[start:start + 6]
                writer.writerow([
                    split, source, label, feature, count, limits["lower"], limits["upper"],
                    min_before, max_before, low, high, low + high, min_after, max_after,
                ])


def feature_matrix(batch):
    return np.column_stack([
        values.to_numpy(zero_copy_only=False).astype(np.float32, copy=False)
        for values in batch.columns
    ])


def fit_scaler(dataset, features):
    scaler = StandardScaler()
    train_batches = dataset.scanner(
        columns=features, filter=ds.field("split") == "train", batch_size=BATCH_SIZE
    ).to_batches()
    for batch in train_batches:
        if batch.num_rows:
            scaler.partial_fit(feature_matrix(batch))
    return scaler


def write_mlp_input(dataset, path, features, scaler):
    metadata = ["source_file", "source_row", "split", "target"]
    schema = pa.schema([
        *(pa.field(name, pa.float32()) for name in features),
        *(dataset.schema.field(name) for name in metadata),
    ])
    with pq.ParquetWriter(path, schema, compression="zstd") as writer:
        for batch in dataset.to_batches(columns=[*features, *metadata], batch_size=BATCH_SIZE):
            values = feature_matrix(batch.select(features))
            transformed = scaler.transform(values, copy=False)
            if transformed.dtype != np.float32 or not np.isfinite(transformed).all():
                raise ValueError("MLP input must contain finite float32 values")
            writer.write_batch(pa.RecordBatch.from_arrays([
                *(pa.array(transformed[:, index]) for index in range(len(features))),
                *(batch[name] for name in metadata),
            ], schema=schema))


def filter_collisions(db, relation, features, model, *, preserve_test=False):
    fields = ", ".join(map(column, features))
    # Both the RF cast and the output of StandardScaler for MLP use float32.
    casts = [f"CAST({column(name)} AS FLOAT)" for name in features]
    fingerprint = f"hash({', '.join(casts)})"
    vector = ", ".join(f"{cast} AS {column(name)}" for name, cast in zip(features, casts))
    target = "CASE WHEN split <> 'test' THEN target END" if preserve_test else "target"
    exclusion = "mixed OR priority < keep_priority"
    if preserve_test:
        exclusion = f"split <> 'test' AND ({exclusion})"
    db.execute(f"""
        CREATE OR REPLACE TEMP TABLE input_collisions AS
        WITH repeated AS (
            SELECT {fingerprint} AS fingerprint FROM {relation}
            GROUP BY fingerprint HAVING count(*) > 1
        ), candidates AS (
            SELECT {vector}, source_file, source_row, split, {target} AS target,
                   CASE split WHEN 'test' THEN 2 WHEN 'validation' THEN 1 ELSE 0 END AS priority
            FROM {relation}
            WHERE {fingerprint} IN (SELECT fingerprint FROM repeated)
        ), membership AS (
            SELECT source_file, source_row, split, priority,
                   max(priority) OVER vector AS keep_priority,
                   min(priority) OVER vector <> max(priority) OVER vector AS shared,
                   min(target) OVER vector <> max(target) OVER vector AS mixed,
                   row_number() OVER vector AS member
            FROM candidates WINDOW vector AS (PARTITION BY {fields})
        )
        SELECT * FROM membership WHERE shared OR mixed
    """)
    [(shared, mixed)] = db.execute("""
        SELECT coalesce(count_if(shared AND member = 1), 0),
               coalesce(count_if(mixed AND member = 1), 0)
        FROM input_collisions
    """).fetchall()
    removed = dict.fromkeys(SPLITS, 0)
    removed.update(db.execute(f"""
        SELECT split, count(*) FROM input_collisions
        WHERE {exclusion} GROUP BY split
    """).fetchall())
    db.execute(f"""
        INSERT INTO excluded SELECT source_file, source_row FROM input_collisions
        WHERE {exclusion}
    """).fetchall()
    result = {"model": model, "shared_vectors": shared, "mixed_vectors": mixed, "removed": removed}
    if preserve_test:
        result["removed_for_test_overlap"] = dict(db.execute("""
            SELECT split, count(*) FROM input_collisions
            WHERE keep_priority = 2 AND priority < 2 GROUP BY split
        """).fetchall())
    print(json.dumps(result), flush=True)
    return result


def prepare_model_inputs(db, features, parquet_path, *, preserve_test=False):
    history = []
    mlp_path = parquet_path.with_name("mlp_input.parquet")
    while True:
        bounds, expressions = clipping_plan(db)
        print(f"Train-fitted clipping bounds: {bounds}", flush=True)
        values = ", ".join(
            f"{expressions[name]} AS {column(name)}" if name in expressions else column(name)
            for name in features
        )
        db.sql(f"""
            SELECT {values}, Label, target, source_file, source_row, group_id, split FROM partitioned
        """).create_view("clipped", replace=True)
        rf = filter_collisions(db, "clipped", features, "Random Forest", preserve_test=preserve_test)
        history.append(rf)
        if any(rf["removed"].values()):
            continue

        db.sql("SELECT * FROM clipped ORDER BY source_file, source_row").write_parquet(
            str(parquet_path), compression="zstd", row_group_size=BATCH_SIZE
        )
        dataset = ds.dataset(parquet_path, format="parquet")
        scaler = fit_scaler(dataset, features)
        write_mlp_input(dataset, mlp_path, features, scaler)
        db.from_parquet(str(mlp_path)).create_view("mlp_input", replace=True)
        mlp = filter_collisions(db, "mlp_input", features, "MLP", preserve_test=preserve_test)
        history.append(mlp)
        if not any(mlp["removed"].values()):
            if any(result["shared_vectors"] or result["mixed_vectors"] for result in (rf, mlp)):
                raise ValueError("The final model inputs contain shared or conflicting feature vectors")
            return bounds, expressions, scaler, history


def verify_partitions(db, parquet_path, features, source_rows):
    db.from_parquet(str(parquet_path)).create_view("prepared")
    split_rows = db.execute("""
        SELECT split, count(*) AS rows, count(*) FILTER (WHERE target = 0) AS benign,
               count(*) FILTER (WHERE target = 1) AS attack
        FROM prepared GROUP BY split ORDER BY split
    """).fetchall()
    split_sizes = {name: rows for name, rows, _, _ in split_rows}
    if set(split_sizes) != set(SPLITS):
        raise ValueError(f"Unexpected partitions: {split_sizes}")
    conflict_groups, = db.execute("SELECT count(*) FROM conflicts").fetchone()
    conflict_rows, = db.execute(f"""
        SELECT count(*) FROM source SEMI JOIN conflicts USING ({', '.join(map(column, features))})
    """).fetchone()
    excluded_rows, = db.execute("SELECT count(*) FROM excluded").fetchone()
    retained = sum(split_sizes.values())
    if retained != source_rows - conflict_rows - excluded_rows:
        raise ValueError("Partition sizes do not reconcile with source and excluded rows")

    duplicate_ids, invalid_labels = db.execute("""
        SELECT count(*) - count(DISTINCT (source_file, source_row)),
            count(*) FILTER (WHERE Label IS NULL OR target IS NULL
                OR target <> (Label <> 'Benign')::UTINYINT
                OR (Label LIKE 'Web Attack%' AND Label NOT IN (
                    'Web Attack - Brute Force', 'Web Attack - XSS', 'Web Attack - Sql Injection'
                )))
        FROM prepared
    """).fetchone()
    shared_groups, = db.execute("""
        SELECT count(*) FROM (
            SELECT group_id FROM prepared GROUP BY group_id HAVING min(split) <> max(split)
        )
    """).fetchone()
    feature_sql = ", ".join(map(column, features))
    shared_vectors, = db.execute(f"""
        SELECT count(*) FROM (
            SELECT hash({feature_sql}) AS fingerprint
            FROM prepared GROUP BY fingerprint HAVING min(split) <> max(split)
        )
    """).fetchone()
    if duplicate_ids or invalid_labels or shared_groups or shared_vectors:
        raise ValueError(
            f"Unexpected duplicate IDs ({duplicate_ids}), labels ({invalid_labels}), "
            f"shared groups ({shared_groups}), or shared feature fingerprints ({shared_vectors})"
        )
    label_rows = db.execute("""
        SELECT Label, split, count(*) FROM prepared GROUP BY Label, split ORDER BY Label, split
    """).fetchall()
    print(json.dumps({
        "source_rows": source_rows, "conflict_groups": conflict_groups, "conflict_rows": conflict_rows,
        "excluded_at_model_input": excluded_rows,
        "split_rows": split_rows, "label_rows": label_rows,
        "duplicate_ids": duplicate_ids, "invalid_labels": invalid_labels,
        "shared_groups": shared_groups, "shared_processed_fingerprints": shared_vectors,
    }), flush=True)
    return split_sizes


def prepare_outputs(sources, features, parquet_path, preprocessing_path, audit_path):
    with duckdb.connect(config={"threads": 4, "temp_directory": str(parquet_path.parent / "spill")}) as db:
        db.from_parquet(
            [str(path) for path in sources], filename=True, file_row_number=True, union_by_name=True
        ).create_view("source")
        source_rows, = db.execute("SELECT count(*) FROM source").fetchone()
        print(f"Grouping {source_rows:,} source rows and preparing the split", flush=True)
        prepare_partitions(db, features)
        bounds, expressions, scaler, history = prepare_model_inputs(db, features, parquet_path)
        write_clipping_log(db, audit_path, bounds, expressions)
        split_sizes = verify_partitions(db, parquet_path, features, source_rows)

    if not np.all(scaler.n_samples_seen_ == split_sizes["train"]):
        raise ValueError("StandardScaler did not learn from exactly the training partition")

    joblib.dump({
        "features": features, "scaler": scaler, "clip_bounds": bounds,
        "upper_percentile": UPPER_PERCENTILE, "split_seed": SEED,
        "split_sizes": split_sizes, "dataset": DATASET.name,
        "input_vector_audit": history,
    }, preprocessing_path)
    restored = joblib.load(preprocessing_path)
    dataset = ds.dataset(parquet_path, format="parquet")
    for split in SPLITS:
        sample = dataset.head(256, columns=features, filter=ds.field("split") == split)
        values = feature_matrix(sample)
        transformed = restored["scaler"].transform(values)
        if transformed.shape != (256, len(features)) or not np.isfinite(transformed).all():
            raise ValueError(f"Invalid transformed sample for {split}: {transformed.shape}")
        print(f"{split}: reloaded scaler transformed a finite {transformed.shape} batch", flush=True)


def main():
    sources = sorted(DATA.glob("*-no-metadata.parquet"))
    if len(sources) != 8:
        raise ValueError(f"Expected eight source Parquet files in {DATA}, found {len(sources)}")
    columns = pq.read_schema(sources[0]).names
    features = [name for name in columns if name != "Label"]
    if len(features) != 77 or "Label" not in columns or any(
        pq.read_schema(path).names != columns for path in sources
    ):
        raise ValueError("The input schemas must share the same 77 feature columns and Label")

    with TemporaryDirectory(prefix="day3-full-scope-", dir=DATA) as work:
        folder = Path(work)
        parquet_path = folder / DATASET.name
        preprocessing_path = folder / PREPROCESSING.name
        audit_path = folder / CLIPPING_LOG.name
        # End the reading process before renaming its validated Parquet on Windows.
        worker = get_context("spawn").Process(
            target=prepare_outputs,
            args=(sources, features, parquet_path, preprocessing_path, audit_path),
        )
        worker.start()
        worker.join()
        if worker.exitcode != 0:
            raise RuntimeError(f"Full-scope preparation failed with exit code {worker.exitcode}")

        parquet_path.replace(DATASET)
        preprocessing_path.replace(PREPROCESSING)
        audit_path.replace(CLIPPING_LOG)
        print(f"Saved {DATASET.name}, {PREPROCESSING.name}, and {CLIPPING_LOG.name}", flush=True)


if __name__ == "__main__":
    main()
