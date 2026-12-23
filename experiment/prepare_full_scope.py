import csv
import json
from multiprocessing import get_context
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
import joblib
import numpy as np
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
        CREATE TEMP VIEW partitioned AS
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


def clipping_plan(db):
    bounds = {}
    for feature in LENGTH_FEATURES:
        field = column(feature)
        upper = db.execute(f"""
            SELECT quantile_disc({field}, ?)
            FROM partitioned WHERE split = 'train' AND {field} >= 0
        """, [UPPER_PERCENTILE]).fetchone()[0]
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
    return np.column_stack([values.to_numpy(zero_copy_only=False) for values in batch.columns])


def fit_scaler(dataset, features):
    scaler = StandardScaler()
    train_batches = dataset.scanner(
        columns=features, filter=ds.field("split") == "train", batch_size=BATCH_SIZE
    ).to_batches()
    for batch in train_batches:
        if batch.num_rows:
            scaler.partial_fit(feature_matrix(batch))
    return scaler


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
    retained = sum(split_sizes.values())
    if retained != source_rows - conflict_rows:
        raise ValueError("Partition sizes do not reconcile with source and conflicting rows")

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
        "split_rows": split_rows, "label_rows": label_rows,
        "duplicate_ids": duplicate_ids, "invalid_labels": invalid_labels,
        "shared_groups": shared_groups, "shared_processed_fingerprints": shared_vectors,
    }), flush=True)
    return split_sizes


def prepare_outputs(sources, features, parquet_path, preprocessing_path, audit_path):
    with duckdb.connect(config={"threads": 4}) as db:
        db.from_parquet(
            [str(path) for path in sources], filename=True, file_row_number=True, union_by_name=True
        ).create_view("source")
        source_rows, = db.execute("SELECT count(*) FROM source").fetchone()
        print(f"Grouping {source_rows:,} source rows and preparing the split", flush=True)
        prepare_partitions(db, features)
        bounds, expressions = clipping_plan(db)
        print(f"Train-fitted clipping bounds: {bounds}", flush=True)
        write_clipping_log(db, audit_path, bounds, expressions)

        values = ", ".join(
            f"{expressions[name]} AS {column(name)}" if name in expressions else column(name)
            for name in features
        )
        db.sql(f"""
            SELECT {values}, Label, target, source_file, source_row, group_id, split FROM partitioned
        """).write_parquet(str(parquet_path), compression="zstd", row_group_size=BATCH_SIZE)
        print("Checking the saved Parquet and fitting StandardScaler on train", flush=True)
        split_sizes = verify_partitions(db, parquet_path, features, source_rows)

    dataset = ds.dataset(parquet_path, format="parquet")
    scaler = fit_scaler(dataset, features)
    if not np.all(scaler.n_samples_seen_ == split_sizes["train"]):
        raise ValueError("StandardScaler did not learn from exactly the training partition")

    joblib.dump({
        "features": features, "scaler": scaler, "clip_bounds": bounds,
        "upper_percentile": UPPER_PERCENTILE, "split_seed": SEED,
        "split_sizes": split_sizes, "dataset": DATASET.name,
    }, preprocessing_path)
    restored = joblib.load(preprocessing_path)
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
