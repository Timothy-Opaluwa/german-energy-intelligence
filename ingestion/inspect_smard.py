from ingestion.smard_client import SmardClient


def main():
    client = SmardClient()

    total_records = 0
    successful_series = 0

    print(
        f"{'Energy type':<23}"
        f"{'ID':>7}"
        f"{'Chunks':>9}"
        f"{'Records':>10}"
        f"{'Missing':>10}"
    )

    print("-" * 59)

    for series in client.config["series"]:
        filter_id = series["filter_id"]

        try:
            chunks = client.get_available_chunks(filter_id)

            if len(chunks) < 2:
                raise ValueError("Insufficient chunks")

            chunk_timestamp = chunks[-2]

            payload = client.get_chunk(
                filter_id,
                chunk_timestamp
            )

            records = list(
                client.parse_chunk(
                    payload,
                    series,
                    chunk_timestamp
                )
            )

            if not records:
                raise ValueError("Empty data chunk")

            missing = sum(
                record["reported_value"] is None
                for record in records
            )

            total_records += len(records)
            successful_series += 1

            print(
                f"{series['energy_type']:<23}"
                f"{filter_id:>7}"
                f"{len(chunks):>9}"
                f"{len(records):>10}"
                f"{missing:>10}"
            )

        except Exception as error:
            print(
                f"{series['energy_type']:<23}"
                f"{filter_id:>7}  ERROR: {error}"
            )

    print("-" * 59)
    print(f"Successful series: {successful_series}")
    print(f"Configured series: {len(client.config['series'])}")
    print(f"Total records: {total_records}")

    if successful_series != len(client.config["series"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
