from pathlib import Path

import pyarrow.parquet as pq


def main():
    base_dir = Path("data/dlt_pilot")

    files = [
        path
        for path in base_dir.rglob("*.parquet")
        if "smard_observations" in path.parts
    ]

    if not files:
        raise RuntimeError(
            "No SMARD Parquet files found"
        )

    keys = set()
    total = 0
    duplicates = 0
    missing = 0
    zeros = 0

    for path in files:
        table = pq.read_table(path)

        print("\nFile:", path.name)
        print("Rows:", table.num_rows)
        print("\nSchema:")
        print(table.schema)

        for row in table.to_pylist():
            total += 1

            key = (
                row["filter_id"],
                row["region"],
                row["timestamp_utc"],
            )

            if key in keys:
                duplicates += 1

            keys.add(key)

            value = row["reported_value"]

            if value is None:
                missing += 1
            elif value == 0:
                zeros += 1

        print("\nSample records:")
        for row in table.slice(0, 3).to_pylist():
            print(row)

    print("\nTotal records:", total)
    print("Unique keys:", len(keys))
    print("Duplicate keys:", duplicates)
    print("Missing values:", missing)
    print("Zero values:", zeros)

    if total != 672 or duplicates:
        raise RuntimeError(
            "Pilot data verification failed"
        )

    print("\nLocal pilot verification: PASS")


if __name__ == "__main__":
    main()
