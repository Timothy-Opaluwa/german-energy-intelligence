import re

import requests


BASE_URL = (
    "https://opendata.dwd.de/climate_environment/"
    "CDC/observations_germany/climate/hourly"
)

DATASETS = {
    "wind_historical": "wind/historical/",
    "wind_recent": "wind/recent/",
    "solar": "solar/",
}


def main():
    for name, directory in DATASETS.items():
        url = f"{BASE_URL}/{directory}"

        response = requests.get(url, timeout=60)
        response.raise_for_status()

        files = sorted(set(re.findall(
            r'href="([^"]+\.zip)"',
            response.text
        )))

        print(f"\nDataset: {name}")
        print(f"Available ZIP files: {len(files)}")

        print("First five files:")

        for filename in files[:5]:
            print(filename)

        print("Last five files:")

        for filename in files[-5:]:
            print(filename)


if __name__ == "__main__":
    main()
