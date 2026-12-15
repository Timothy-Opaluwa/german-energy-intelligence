import csv
import io
import re
import zipfile
from urllib.parse import urljoin

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class DwdClient:

    BASE_URL = (
        "https://opendata.dwd.de/climate_environment/"
        "CDC/observations_germany/climate/hourly/"
    )

    DIRECTORIES = {
        "wind_historical": "wind/historical/",
        "wind_recent": "wind/recent/",
        "solar": "solar/",
    }

    def __init__(self, timeout=60):
        self.timeout = timeout
        self.session = requests.Session()

        retry = Retry(
            total=2,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"],
        )

        self.session.mount(
            "https://",
            HTTPAdapter(max_retries=retry)
        )

    def discover_archives(self, dataset):
        directory = self.DIRECTORIES[dataset]
        url = urljoin(self.BASE_URL, directory)

        response = self.session.get(
            url, timeout=self.timeout
        )
        response.raise_for_status()

        filenames = sorted(set(re.findall(
            r'href="([^"]+\.zip)"',
            response.text
        )))

        return [
            {
                "filename": filename,
                "source_url": urljoin(url, filename),
                "dataset": dataset,
            }
            for filename in filenames
        ]

    def download_archive(self, source_url):
        response = self.session.get(
            source_url, timeout=self.timeout
        )
        response.raise_for_status()

        return response.content

    @staticmethod
    def parse_archive(content):
        with zipfile.ZipFile(io.BytesIO(content)) as archive:

            files = [
                name for name in archive.namelist()
                if name.startswith("produkt_")
                and name.endswith(".txt")
            ]

            if len(files) != 1:
                raise ValueError(
                    "Expected one observation file"
                )

            with archive.open(files[0]) as raw_file:
                with io.TextIOWrapper(
                    raw_file, encoding="latin-1"
                ) as text_file:

                    reader = csv.DictReader(
                        text_file,
                        delimiter=";",
                        skipinitialspace=True
                    )

                    for row in reader:
                        yield {
                            key.strip(): value.strip()
                            for key, value in row.items()
                        }

    @staticmethod
    def parse_number(value):
        if value is None or not value.strip():
            return None

        number = float(value)

        if number == -999:
            return None

        return number
