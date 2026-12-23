import argparse
from collections import Counter, defaultdict
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_LABELS = {
    "Benign-Monday": {"Benign": 458_831},
    "Botnet-Friday": {"Benign": 174_601, "Bot": 1_437},
    "Bruteforce-Tuesday": {"Benign": 380_564, "FTP-Patator": 5_931, "SSH-Patator": 3_219},
    "DDoS-Friday": {"Benign": 93_250, "DDoS": 128_014},
    "DoS-Wednesday": {
        "Benign": 391_235, "DoS GoldenEye": 10_286, "DoS Hulk": 172_846,
        "DoS Slowhttptest": 5_228, "DoS slowloris": 5_385, "Heartbleed": 11,
    },
    "Infiltration-Thursday": {"Benign": 207_594, "Infiltration": 36},
    "Portscan-Friday": {"Benign": 117_566, "PortScan": 1_956},
    "WebAttacks-Thursday": {
        "Benign": 153_677, "Web Attack \ufffd Brute Force": 1_470,
        "Web Attack \ufffd Sql Injection": 21, "Web Attack \ufffd XSS": 652,
    },
}
NORMALIZED_LABEL = """
    CASE
        WHEN Label LIKE 'Web Attack%Brute Force' THEN 'Web Attack - Brute Force'
        WHEN Label LIKE 'Web Attack%Sql Injection' THEN 'Web Attack - Sql Injection'
        WHEN Label LIKE 'Web Attack%XSS' THEN 'Web Attack - XSS'
        ELSE Label
    END
"""


def column(name):
    return '"' + name.replace('"', '""') + '"'


def inventory_log(sources, schemas, by_file, label_counts):
    total = sum(label_counts.values())
    benign = label_counts["Benign"]
    attacks = total - benign
    lines = [
        "CIC-IDS2017 Cleaned V3 | Inventory for the 8-file experiment",
        f"DuckDB {duckdb.__version__} | Raw Parquet values before label normalization",
        "Input: data/*-no-metadata.parquet",
        "",
    ]
    for source in sources:
        labels = by_file[source.name]
        count = sum(labels.values())
        lines.extend([
            source.name,
            f"  Rows: {count:,}",
            f"  Benign: {labels['Benign']:,} | Attack: {count - labels['Benign']:,}",
            f"  Columns: {len(schemas[source])} | Feature columns: {len(schemas[source]) - 1}",
            "  Label column: 'Label'",
            *(f"  {ascii(label)}: {rows:,}" for label, rows in sorted(labels.items())),
            "",
        ])
    lines.extend([
        f"Files: {len(sources)} | Distinct labels: {len(label_counts)} | File/label pairs: {sum(map(len, by_file.values()))}",
        f"TOTAL ROWS: {total:,} | Benign: {benign:,} | Attack: {attacks:,} ({attacks / total:.2%})",
        "Reference inventory: all 22 per-file label counts match.",
    ])
    return lines


def schema_log(db, sources, schemas, features, by_file):
    reference = schemas[sources[0]]
    lines = [
        "CIC-IDS2017 Cleaned V3 | Schema and value checks for all 8 files",
        f"DuckDB {duckdb.__version__} | PyArrow {pa.__version__}",
        f"Schema reference: {sources[0].name}",
        "",
    ]
    observed_types = defaultdict(set)
    totals = Counter()
    checks = {
        "Null feature cells": "{} IS NULL",
        "NaN feature cells": "isnan({})",
        "Infinite feature cells": "isinf({})",
    }
    for source in sources:
        schema = schemas[source]
        changes = []
        for name in features:
            current = schema.field(name).type
            original = reference.field(name).type
            observed_types[name].add(str(current))
            if current != original:
                changes.append(f"    {name}: {original} -> {current}")
        lines.extend([
            source.name,
            f"  Rows checked: {sum(by_file[source.name].values()):,}",
            f"  Columns: {len(schema)} | Feature columns: {len(features)}",
            "  Missing columns: [] | Extra columns: [] | Same column order: True",
            f"  Type differences: {len(changes)}",
            *changes,
        ])
        for label, predicate in checks.items():
            fields = features if label == "Null feature cells" else [
                name for name in features if pa.types.is_floating(schema.field(name).type)
            ]
            counts = ", ".join(f"count(*) FILTER (WHERE {predicate.format(column(name))})" for name in fields)
            values = db.execute(f"SELECT {counts} FROM read_parquet(?)", [str(source)]).fetchone()
            count = sum(values)
            totals[label] += count
            lines.append(f"  {label}: {count:,}")
        duration_min, header_min, duration_count, header_count = db.execute("""
            SELECT min("Flow Duration"), min("Fwd Header Length"),
                   count(*) FILTER (WHERE "Flow Duration" < 0),
                   count(*) FILTER (WHERE "Fwd Header Length" < 0)
            FROM read_parquet(?)
        """, [str(source)]).fetchone()
        totals["negative_duration"] += duration_count
        totals["negative_header"] += header_count
        lines.extend([
            f"  Flow Duration: min={duration_min:,} | negative rows={duration_count:,}",
            f"  Fwd Header Length: min={header_min:,} | negative rows={header_count:,}",
            "",
        ])
    lines.extend([
        f"Total rows checked: {sum(sum(labels.values()) for labels in by_file.values()):,}",
        "Total null / NaN / infinite feature cells: " + " / ".join(f"{totals[key]:,}" for key in checks),
        f"Total negative Flow Duration rows: {totals['negative_duration']:,}",
        f"Total negative Fwd Header Length rows: {totals['negative_header']:,}",
        "",
        "Types for merge (varying columns):",
    ])
    duckdb_types = {"BIGINT": "int64", "INTEGER": "int32", "SMALLINT": "int16"}
    for name, types in observed_types.items():
        if len(types) > 1:
            merged_type, = db.execute(f"SELECT typeof({column(name)}) FROM source LIMIT 1").fetchone()
            lines.append(f"  {name}: {', '.join(sorted(types))} -> {duckdb_types[merged_type]}")
    return lines


def scope_log(db, label_counts):
    rows = db.execute("""
        SELECT filename, Label, normalized_label, count(*)
        FROM normalized GROUP BY ALL ORDER BY filename, normalized_label
    """).fetchall()
    normalized_counts = Counter()
    by_file = defaultdict(list)
    changed = {}
    for filename, raw, label, count in rows:
        normalized_counts[label] += count
        by_file[Path(filename).name].append((label, count))
        if raw != label:
            changed[raw] = (label, count)
    expected = {
        "Web Attack - Brute Force": 1_470, "Web Attack - Sql Injection": 21, "Web Attack - XSS": 652,
    }
    if {label: count for label, count in changed.values()} != expected:
        raise ValueError(f"Unexpected Web Attack mapping: {changed}")
    total = sum(label_counts.values())
    if sum(normalized_counts.values()) != total or len(normalized_counts) != len(label_counts):
        raise ValueError("Label normalization changed the total number of rows or labels")
    benign = normalized_counts["Benign"]
    lines = [
        "CIC-IDS2017 Cleaned V3 | Scope for the 8-file experiment",
        "Keep all 8 source files and 15 labels at the scope selection step.",
        "Binary target: Benign = 0; attack labels = 1.",
        "The following counts use normalized label names and precede duplicate handling.",
        "",
    ]
    for filename, labels in by_file.items():
        lines.extend([filename, *(f"  GIU {label!r}: {count:,}" for label, count in labels), ""])
    web_counts = dict(by_file["WebAttacks-Thursday-no-metadata.parquet"])
    web_total = sum(web_counts.values())
    web_attack = web_total - web_counts["Benign"]
    lines.extend([
        "Web Attack normalization verified on the Parquet input:",
        *(f"  {ascii(raw)} -> {label!r} | before: {count:,} | after: {normalized_counts[label]:,}"
          for raw, (label, count) in sorted(changed.items())),
        f"  WebAttacks-Thursday total before/after: {web_total:,} / {web_total:,}",
        f"  WebAttacks-Thursday Attack before/after: {web_attack:,} / {web_attack:,}",
        "",
        f"Benign: {benign:,} | Attack: {total - benign:,}",
        f"Kept by scope: {total:,} | Excluded by file or label: 0",
        "Rare labels retained: Heartbleed (11), Infiltration (36), Web Attack - Sql Injection (21).",
    ])
    return lines


def duplicate_log(db, features, label_counts):
    fields = ", ".join(map(column, features))
    db.execute(f"""
        CREATE TEMP TABLE candidates AS
        WITH repeated AS (
            SELECT hash({fields}) AS fingerprint FROM normalized
            GROUP BY fingerprint HAVING count(*) > 1
        )
        SELECT filename, normalized_label, {fields} FROM normalized
        WHERE hash({fields}) IN (SELECT fingerprint FROM repeated)
    """)
    db.execute(f"""
        CREATE TEMP TABLE repeated_vectors AS
        SELECT {fields}, count(*) AS rows, count(DISTINCT normalized_label) AS labels,
            count(*) FILTER (WHERE normalized_label = 'Benign') AS benign,
            count(*) FILTER (WHERE normalized_label <> 'Benign') AS attack
        FROM candidates GROUP BY {fields} HAVING count(*) > 1
    """)
    db.execute("CREATE TEMP VIEW conflicts AS SELECT * FROM repeated_vectors WHERE benign > 0 AND attack > 0")
    groups, duplicate_rows, mixed = db.execute("""
        SELECT count(*), sum(rows), count(*) FILTER (WHERE labels > 1) FROM repeated_vectors
    """).fetchone()
    conflict_groups, conflict_rows, conflict_benign, conflict_attacks = db.execute(
        "SELECT count(*), sum(rows), sum(benign), sum(attack) FROM conflicts"
    ).fetchone()
    by_file = db.execute(f"""
        SELECT filename, normalized_label, count(*)
        FROM candidates SEMI JOIN conflicts USING ({fields})
        GROUP BY filename, normalized_label ORDER BY filename, normalized_label
    """).fetchall()
    if sum(count for _, _, count in by_file) != conflict_rows:
        raise ValueError("Conflict totals disagree with the by-file counts")
    legacy_groups, legacy_mixed, legacy_rows = db.execute(f"""
        WITH three_files AS (
            SELECT count(*) AS rows, count(DISTINCT normalized_label) AS labels,
                count(*) FILTER (WHERE normalized_label = 'Benign') AS benign
            FROM candidates
            WHERE ends_with(filename, 'Benign-Monday-no-metadata.parquet')
               OR ends_with(filename, 'DDoS-Friday-no-metadata.parquet')
               OR (ends_with(filename, 'DoS-Wednesday-no-metadata.parquet') AND normalized_label <> 'Heartbleed')
            GROUP BY {fields} HAVING count(*) > 1
        )
        SELECT count(*), count(*) FILTER (WHERE labels > 1),
            sum(rows) FILTER (WHERE benign BETWEEN 1 AND rows - 1)
        FROM three_files
    """).fetchone()

    total = sum(label_counts.values())
    benign = label_counts["Benign"]
    return [
        "CIC-IDS2017 Cleaned V3 | Exact duplicate-vector check on all 8 files",
        f"DuckDB {duckdb.__version__} | 77 features, merged numeric types, normalized attack labels",
        "Candidate buckets use DuckDB hash; each counted group was checked on all 77 feature values.",
        "Duplicate group: at least two records with identical feature vectors.",
        "Benign/Attack conflict: the same vector occurs with both binary targets.",
        "",
        f"checked_rows: {total:,}",
        f"duplicate_groups: {groups:,}",
        f"rows_in_duplicate_groups: {duplicate_rows:,}",
        f"same_label_duplicate_groups: {groups - mixed:,}",
        f"mixed_label_groups: {mixed:,}",
        f"mixed_attack_only_groups: {mixed - conflict_groups:,}",
        f"benign_attack_conflict_groups: {conflict_groups:,}",
        f"rows_in_benign_attack_conflicts: {conflict_rows:,}",
        f"benign_rows_in_conflicts: {conflict_benign:,}",
        f"attack_rows_in_conflicts: {conflict_attacks:,}",
        "",
        "Rows in Benign/Attack conflict groups by source file and normalized label:",
        *(f"  {Path(filename).name} | {label} | {count:,}" for filename, label, count in by_file),
        "",
        "Projected after excluding the Benign/Attack conflict groups alone:",
        f"  Rows: {total - conflict_rows:,} | Benign: {benign - conflict_benign:,} | Attack: {total - benign - conflict_attacks:,}",
        "  This audit reads the source files. The exclusion and split are applied in Day 3.",
        "",
        f"Historical cross-check: three-file scope reproduces {legacy_groups:,} duplicate groups, "
        f"{legacy_mixed:,} mixed groups, and {legacy_rows:,} conflicting rows.",
    ]


def main():
    parser = argparse.ArgumentParser(description="Reproduce the 8-file CIC-IDS2017 inventory and data audits")
    parser.add_argument("--inventory-only", action="store_true", help="Run only the Day 1 file/label inventory")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "report", help="Directory for the text logs")
    args = parser.parse_args()

    expected = {f"{stem}-no-metadata.parquet": counts for stem, counts in EXPECTED_LABELS.items()}
    sources = sorted((ROOT / "data").glob("*-no-metadata.parquet"))
    names = {path.name for path in sources}
    if names != set(expected):
        raise ValueError(f"Missing source files: {sorted(set(expected) - names)}. Extra files: {sorted(names - set(expected))}.")
    schemas = {source: pq.read_schema(source) for source in sources}
    names = schemas[sources[0]].names
    features = [name for name in names if name != "Label"]
    if len(features) != 77 or "Label" not in names or any(schema.names != names for schema in schemas.values()):
        raise ValueError("Expected the same 77 feature columns and Label in all eight files")

    with duckdb.connect(config={"threads": 4}) as db:
        db.from_parquet([str(path) for path in sources], filename=True, union_by_name=True).create_view("source")
        by_file = defaultdict(dict)
        label_counts = Counter()
        for filename, label, count in db.execute("SELECT filename, Label, count(*) FROM source GROUP BY ALL").fetchall():
            by_file[Path(filename).name][label] = count
            label_counts[label] += count
        for filename, counts in expected.items():
            if by_file[filename] != counts:
                raise ValueError(f"The label counts of {filename} differ from Cleaned V3: {by_file[filename]}")

        logs = {"Ngay_02_kiem_ke.txt": inventory_log(sources, schemas, by_file, label_counts)}
        print(f"Inventory: {len(sources)} files, {len(label_counts)} labels, {sum(label_counts.values()):,} rows", flush=True)
        if not args.inventory_only:
            db.execute(f"CREATE TEMP VIEW normalized AS SELECT *, {NORMALIZED_LABEL} AS normalized_label FROM source")
            logs["Ngay_02_pham_vi.txt"] = scope_log(db, label_counts)
            logs["Ngay_02_kiem_tra_cot.txt"] = schema_log(db, sources, schemas, features, by_file)
            logs["Ngay_02_kiem_tra_trung.txt"] = duplicate_log(db, features, label_counts)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    for filename, lines in logs.items():
        path = args.output_dir / filename
        path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        print(f"Saved {path}", flush=True)


if __name__ == "__main__":
    main()
