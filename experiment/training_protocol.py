"""Training inputs and artifact names for the grouped, Friday, and DoS ablation runs."""

import argparse
from pathlib import Path

import duckdb


DOS_DDOS_LABELS = (
    "DDoS", "DoS GoldenEye", "DoS Hulk", "DoS Slowhttptest", "DoS slowloris",
)
ROOT = Path(__file__).resolve().parents[1]

PROTOCOLS = {
    "grouped": {
        "dataset": "cicids2017_full_scope_split.parquet",
        "preprocessing": "mlp_preprocessing_full_scope.joblib",
        "mlp": "day4_mlp_full_scope",
        "rf": "day4_rf_full_scope",
        "result_prefix": "day5_full_scope",
    },
    "friday": {
        "dataset": "cicids2017_friday_holdout_split.parquet",
        "preprocessing": "mlp_preprocessing_friday_holdout.joblib",
        "mlp": "day8_friday_mlp",
        "rf": "day8_friday_rf",
        "result_prefix": "day8_friday",
    },
    "dos-ablation": {
        "dataset": "cicids2017_full_scope_split.parquet",
        "preprocessing": "mlp_preprocessing_full_scope.joblib",
        "mlp": "day8_dos_ablation_mlp",
        "rf": "day8_dos_ablation_rf",
        "result_prefix": "day8_dos_ablation",
    },
}


def select_protocol():
    parser = argparse.ArgumentParser()
    parser.add_argument("--protocol", choices=PROTOCOLS, default="grouped")
    protocol = parser.parse_args().protocol
    settings = PROTOCOLS[protocol]
    print(f"Protocol: {protocol} | dataset={settings['dataset']}", flush=True)
    return protocol, settings


def read_training_split(protocol, split, expected_rows):
    if split not in ("train", "validation"):
        raise ValueError("Training may only read train and validation")

    dataset = ROOT / "data" / PROTOCOLS[protocol]["dataset"]
    query = "SELECT * FROM read_parquet(?) WHERE split = ?"
    params = [str(dataset), split]
    narrow_training = protocol == "dos-ablation" and split == "train"
    if narrow_training:
        labels = ["Benign", *DOS_DDOS_LABELS]
        query += " AND Label IN (SELECT unnest(?)) ORDER BY source_file, source_row"
        params.append(labels)

    rows = duckdb.execute(query, params).fetchdf()
    if narrow_training:
        if not 0 < len(rows) < expected_rows or set(rows["Label"]) != set(labels):
            raise ValueError("The DoS/DDoS ablation must retain Benign and the five selected attack labels")
        print(f"DoS/DDoS training subset: {len(rows):,}/{expected_rows:,} flows", flush=True)
    elif len(rows) != expected_rows:
        raise ValueError(f"{split}: expected {expected_rows:,} rows, found {len(rows):,}")
    return rows
