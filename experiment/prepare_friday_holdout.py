"""Prepare the Monday–Thursday development sets and the Friday RQ4 holdout."""

import json
from multiprocessing import get_context
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
import joblib
import pyarrow.parquet as pq

from audit_full_scope import EXPECTED_LABELS, NORMALIZED_LABEL
from prepare_full_scope import DATA, ROOT, SEED, SPLITS, UPPER_PERCENTILE, column, prepare_model_inputs


DATASET = DATA / "cicids2017_friday_holdout_split.parquet"
PREPROCESSING = DATA / "mlp_preprocessing_friday_holdout.joblib"
AUDIT = ROOT / "results" / "day8_friday_split_audit.json"
FRIDAY_COUNTS = {
    f"{stem}-no-metadata.parquet": sum(labels.values())
    for stem, labels in EXPECTED_LABELS.items() if stem.endswith("-Friday")
}
# Within Monday–Thursday, keep the grouped protocol's 70:15 train/validation ratio.
TRAIN_BUCKETS = 10_000 * 70 // (70 + 15)


def assign_partitions(db, features):
    fields = ", ".join(map(column, features))
    db.execute(f"""
        CREATE TEMP TABLE initial_partitions AS
        WITH grouped AS (
            SELECT {fields}, ({NORMALIZED_LABEL}) AS Label,
                   (Label <> 'Benign')::UTINYINT AS target,
                   parse_filename(filename) AS source_file,
                   file_row_number AS source_row,
                   hash({fields}) AS group_id
            FROM source
        )
        SELECT *, CASE
            WHEN source_file LIKE '%-Friday-no-metadata.parquet' THEN 'test'
            WHEN hash(group_id, {SEED}) % 10000 < {TRAIN_BUCKETS} THEN 'train'
            ELSE 'validation'
        END AS split
        FROM grouped
    """)
    db.execute(f"""
        CREATE TEMP TABLE raw_excluded AS
        WITH repeated AS (
            SELECT group_id FROM initial_partitions
            GROUP BY group_id HAVING count(*) > 1
        ), membership AS (
            SELECT source_file, source_row, split,
                   bool_or(split = 'test') OVER feature_vector AS occurs_on_friday,
                   min(target) FILTER (WHERE split <> 'test') OVER feature_vector <>
                       max(target) FILTER (WHERE split <> 'test') OVER feature_vector AS mixed
            FROM initial_partitions WHERE group_id IN (SELECT group_id FROM repeated)
            WINDOW feature_vector AS (PARTITION BY {fields})
        )
        SELECT source_file, source_row, split,
               CASE WHEN occurs_on_friday THEN 'raw_friday_overlap'
                    ELSE 'raw_mixed_development_labels' END AS reason
        FROM membership WHERE split <> 'test' AND (occurs_on_friday OR mixed)
    """)
    db.execute("""
        CREATE TEMP TABLE excluded AS SELECT source_file, source_row FROM raw_excluded;
        CREATE TEMP VIEW partitioned AS
        SELECT initial_partitions.* FROM initial_partitions
        ANTI JOIN excluded USING (source_file, source_row)
    """).fetchall()


def verify_partitions(db, parquet_path):
    db.from_parquet(str(parquet_path)).create_view("prepared")
    friday_sources = dict(db.execute("""
        SELECT source_file, count(*) FROM prepared WHERE split = 'test' GROUP BY source_file
    """).fetchall())
    if friday_sources != FRIDAY_COUNTS:
        raise ValueError(f"The Friday holdout does not match the source inventory: {friday_sources}")

    [(wrong_split, duplicate_ids, invalid_targets)] = db.execute("""
        SELECT count_if((split = 'test') <> (source_file LIKE '%-Friday-no-metadata.parquet')),
               count(*) - count(DISTINCT (source_file, source_row)),
               count_if(Label IS NULL OR target IS NULL OR target <> (Label <> 'Benign')::UTINYINT)
        FROM prepared
    """).fetchall()
    [(shared_groups,)] = db.execute("""
        SELECT count(*) FROM (
            SELECT group_id FROM prepared GROUP BY group_id HAVING min(split) <> max(split)
        )
    """).fetchall()
    if wrong_split or duplicate_ids or invalid_targets or shared_groups:
        raise ValueError(
            f"Invalid holdout: wrong split={wrong_split}, duplicate IDs={duplicate_ids}, "
            f"invalid targets={invalid_targets}, shared groups={shared_groups}"
        )

    split_rows = db.execute("""
        SELECT split, count(*), count_if(target = 0), count_if(target = 1)
        FROM prepared GROUP BY split ORDER BY split
    """).fetchall()
    if {row[0] for row in split_rows} != set(SPLITS) or any(not row[2] or not row[3] for row in split_rows):
        raise ValueError(f"Each split must contain both binary classes: {split_rows}")
    return split_rows, shared_groups


def prepare_outputs(sources, features, parquet_path, preprocessing_path, audit_path):
    with duckdb.connect(config={"threads": 4, "temp_directory": str(parquet_path.parent / "spill")}) as db:
        db.from_parquet([str(path) for path in sources], filename=True, file_row_number=True,
                        union_by_name=True).create_view("source")
        print("Reserving all Friday records and checking raw feature overlap", flush=True)
        assign_partitions(db, features)
        raw_removals = db.execute("""
            SELECT reason, split, count(*) FROM raw_excluded GROUP BY ALL ORDER BY reason, split
        """).fetchall()
        print("Raw removals by reason and split:", raw_removals, flush=True)
        bounds, _, scaler, history = prepare_model_inputs(db, features, parquet_path, preserve_test=True)
        split_rows, shared_groups = verify_partitions(db, parquet_path)
        label_rows = db.execute("""
            SELECT split, Label, count(*) FROM prepared GROUP BY ALL ORDER BY split, Label
        """).fetchall()
        [(excluded_rows,)] = db.execute("SELECT count(*) FROM excluded").fetchall()
        [(source_rows,)] = db.execute("SELECT count(*) FROM initial_partitions").fetchall()

    split_sizes = {name: rows for name, rows, _, _ in split_rows}
    if sum(split_sizes.values()) != source_rows - excluded_rows:
        raise ValueError("Source, exclusions, and split totals do not reconcile")
    if scaler.n_samples_seen_ != split_sizes["train"]:
        raise ValueError("The scaler was not fitted on exactly the retained training rows")

    audit = {
        "source_rows": source_rows,
        "split_rows": split_rows,
        "label_rows": label_rows,
        "friday_source_rows": FRIDAY_COUNTS,
        "raw_removals": raw_removals,
        "excluded_rows": excluded_rows,
        "shared_raw_groups": shared_groups,
        "input_vector_audit": history,
        "clip_bounds": bounds,
        "train_fraction_of_development": TRAIN_BUCKETS / 10_000,
        "split_seed": SEED,
    }
    joblib.dump({
        "features": features, "scaler": scaler, "clip_bounds": bounds,
        "upper_percentile": UPPER_PERCENTILE, "split_seed": SEED,
        "split_sizes": split_sizes, "dataset": DATASET.name,
        "input_vector_audit": history,
    }, preprocessing_path)
    audit_path.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print("Split        Rows      Benign    Attack", flush=True)
    for name, rows, benign, attack in split_rows:
        print(f"{name:11s} {rows:9,d} {benign:9,d} {attack:9,d}", flush=True)
    print(f"Excluded Monday–Thursday rows: {excluded_rows:,}", flush=True)


def main():
    sources = sorted(DATA.glob("*-no-metadata.parquet"))
    expected = {f"{stem}-no-metadata.parquet" for stem in EXPECTED_LABELS}
    if {path.name for path in sources} != expected:
        raise ValueError("Expected the eight audited CIC-IDS2017 Cleaned V3 source Parquet files")
    columns = pq.read_schema(sources[0]).names
    features = [name for name in columns if name != "Label"]
    if len(features) != 77 or "Label" not in columns or any(
        pq.read_schema(path).names != columns for path in sources
    ):
        raise ValueError("The eight inputs must share the same 77 feature columns and Label")

    with TemporaryDirectory(prefix="day8-friday-", dir=DATA) as work:
        folder = Path(work)
        staged = [folder / path.name for path in (DATASET, PREPROCESSING, AUDIT)]
        # Release DuckDB and Arrow file handles before replacing the staged files on Windows.
        worker = get_context("spawn").Process(target=prepare_outputs, args=(sources, features, *staged))
        worker.start()
        worker.join()
        if worker.exitcode != 0:
            raise RuntimeError(f"Friday holdout preparation failed with exit code {worker.exitcode}")
        for temp_path, target in zip(staged, (DATASET, PREPROCESSING, AUDIT), strict=True):
            temp_path.replace(target)
    print("OK: Friday holdout preserved and RF/MLP inputs have no cross-split overlap", flush=True)


if __name__ == "__main__":
    main()
