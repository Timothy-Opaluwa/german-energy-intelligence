from collections import Counter

from ingestion.smard_resources import smard_monthly


def main():
    counts = Counter()
    missing = Counter()
    keys = set()
    duplicates = 0

    for row in smard_monthly("2020-01"):
        energy_type = row["energy_type"]

        counts[energy_type] += 1

        key = (
            row["filter_id"],
            row["region"],
            row["timestamp_utc"],
        )

        if key in keys:
            duplicates += 1

        keys.add(key)

        if row["reported_value"] is None:
            missing[energy_type] += 1

    print("\nJanuary 2020 extraction results")
    print("-" * 55)

    for energy_type, count in sorted(counts.items()):
        print(
            f"{energy_type:22} "
            f"rows={count:5} "
            f"missing={missing[energy_type]}"
        )

    print("\nTotal records:", sum(counts.values()))
    print("Unique keys:", len(keys))
    print("Duplicate keys:", duplicates)
    print("Energy series:", len(counts))

    if duplicates or len(counts) != 13:
        raise RuntimeError(
            "Historical extraction verification failed"
        )

    print("\nHistorical extraction verification: PASS")


if __name__ == "__main__":
    main()
