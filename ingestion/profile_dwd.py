import csv
from pathlib import Path


def main():
    directory = Path(
        "data/exploration/dwd/wind_sample"
    )

    file_path = next(directory.glob("produkt_*.txt"))

    with file_path.open(encoding="latin-1") as file:
        reader = csv.DictReader(
            file,
            delimiter=";",
            skipinitialspace=True
        )

        records = [
            {
                key.strip(): value.strip()
                for key, value in row.items()
            }
            for row in reader
        ]

    speeds = [
        float(row["F"])
        for row in records
        if row["F"] not in ("-999", "-999.0", "")
    ]

    missing_speed = len(records) - len(speeds)

    missing_direction = sum(
        row["D"] in ("-999", "-999.0", "")
        for row in records
    )

    unique_keys = {
        (row["STATIONS_ID"], row["MESS_DATUM"])
        for row in records
    }

    print("Station:", records[0]["STATIONS_ID"])
    print("Total observations:", len(records))
    print("First timestamp:", records[0]["MESS_DATUM"])
    print("Last timestamp:", records[-1]["MESS_DATUM"])
    print("Missing wind speed:", missing_speed)
    print("Missing wind direction:", missing_direction)
    print("Duplicate keys:", len(records) - len(unique_keys))

    if speeds:
        print("Minimum wind speed:", min(speeds))
        print("Maximum wind speed:", max(speeds))
        print("Average wind speed:", round(
            sum(speeds) / len(speeds), 2
        ))

    print("\nFirst three parsed records:")

    for record in records[:3]:
        print(record)


if __name__ == "__main__":
    main()
