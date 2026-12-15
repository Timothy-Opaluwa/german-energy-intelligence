import dlt

from ingestion.smard_client import SmardClient


@dlt.resource(
    name="smard_observations",
    primary_key=["filter_id", "region", "timestamp_utc"],
    write_disposition="replace",
)
def smard_sample():
    client = SmardClient()

    series = next(
        item for item in client.config["series"]
        if item["energy_type"] == "solar"
        and item["metric"] == "generation"
    )

    filter_id = series["filter_id"]

    chunks = client.get_available_chunks(filter_id)

    if len(chunks) < 2:
        raise RuntimeError(
            "Insufficient SMARD historical chunks"
        )

    chunk_timestamp = chunks[-2]

    payload = client.get_chunk(
        filter_id,
        chunk_timestamp
    )

    yield from client.parse_chunk(
        payload,
        series,
        chunk_timestamp
    )
