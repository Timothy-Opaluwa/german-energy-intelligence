import json
from datetime import datetime, timezone
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class SmardClient:

    def __init__(self, config_path="config/settings.json"):
        with Path(config_path).open(encoding="utf-8") as file:
            self.config = json.load(file)["smard"]

        self.base_url = self.config["base_url"]
        self.region = self.config["region"]
        self.resolution = self.config["resolution"]
        self.timeout = self.config["timeout_seconds"]

        self.session = requests.Session()

        retry = Retry(
            total=self.config["max_attempts"] - 1,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"],
        )

        self.session.mount(
            "https://",
            HTTPAdapter(max_retries=retry)
        )

    def _get_json(self, url):
        response = self.session.get(
            url,
            timeout=self.timeout
        )
        response.raise_for_status()
        return response.json()

    def get_available_chunks(self, filter_id):
        url = (
            f"{self.base_url}/{filter_id}/"
            f"{self.region}/index_{self.resolution}.json"
        )

        payload = self._get_json(url)
        timestamps = payload["timestamps"]

        if not isinstance(timestamps, list):
            raise ValueError("Invalid timestamp index")

        return sorted(set(timestamps))

    def get_chunk_url(self, filter_id, chunk_timestamp):
        return (
            f"{self.base_url}/{filter_id}/{self.region}/"
            f"{filter_id}_{self.region}_"
            f"{self.resolution}_{chunk_timestamp}.json"
        )

    def get_chunk(self, filter_id, chunk_timestamp):
        url = self.get_chunk_url(
            filter_id,
            chunk_timestamp
        )

        return self._get_json(url)

    @staticmethod
    def timestamp_to_utc(timestamp_ms):
        return datetime.fromtimestamp(
            timestamp_ms / 1000,
            tz=timezone.utc
        )

    def parse_chunk(self, payload, series, chunk_timestamp):
        filter_id = series["filter_id"]
        source_url = self.get_chunk_url(
            filter_id,
            chunk_timestamp
        )

        ingested_at = datetime.now(timezone.utc)

        observations = payload["series"]

        if not isinstance(observations, list):
            raise ValueError("Invalid SMARD series")

        for observation in observations:

            if not isinstance(observation, list) or len(observation) != 2:
                raise ValueError("Invalid SMARD observation")

            timestamp_ms, value = observation

            if type(timestamp_ms) is not int:
                raise ValueError("Invalid measurement timestamp")

            if value is not None and type(value) not in (int, float):
                raise ValueError("Invalid measurement value")

            yield {
                "timestamp_utc": self.timestamp_to_utc(
                    timestamp_ms
                ),
                "filter_id": filter_id,
                "energy_type": series["energy_type"],
                "metric": series["metric"],
                "category": series["category"],
                "region": self.region,
                "resolution": self.resolution,
                "reported_value": value,
                "unit": self.config["unit"],
                "source_chunk_timestamp": chunk_timestamp,
                "source_url": source_url,
                "source_attribution": self.config["attribution"],
                "ingested_at": ingested_at,
            }
