from ingestion.dwd_client import DwdClient


def main():
    client = DwdClient()

    samples = {
        "wind_recent": "stundenwerte_FF_00011_akt.zip",
        "solar": "stundenwerte_ST_00183_row.zip",
    }

    for dataset, filename in samples.items():

        archives = client.discover_archives(dataset)

        selected = next(
            archive for archive in archives
            if archive["filename"] == filename
        )

        content = client.download_archive(
            selected["source_url"]
        )

        count = 0
        first = None
        last = None
        missing = 0

        column = "F" if dataset == "wind_recent" else "FG_LBERG"

        for record in client.parse_archive(content):

            if first is None:
                first = record

            last = record
            count += 1

            if client.parse_number(record[column]) is None:
                missing += 1

        print(f"\nDataset: {dataset}")
        print(f"Available archives: {len(archives)}")
        print(f"Downloaded bytes: {len(content):,}")
        print(f"Total observations: {count:,}")
        print(f"Missing {column} values: {missing:,}")
        print("First record:", first)
        print("Last record:", last)


if __name__ == "__main__":
    main()
