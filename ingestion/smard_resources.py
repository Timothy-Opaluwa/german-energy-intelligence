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


@dlt.resource(
    name="smard_observations",
    primary_key=[
        "filter_id",
        "region",
        "timestamp_utc",
    ],
    write_disposition="replace",
    columns={
        "reported_value": {
            "data_type": "double",
            "nullable": True,
        }
    },
)
def smard_monthly(period):
    from bisect import bisect_left, bisect_right

    from ingestion.date_ranges import month_bounds

    client = SmardClient()

    start, end = month_bounds(period)

    start_ms = int(start.timestamp() * 1000)
    end_ms = int(end.timestamp() * 1000)

    for series in client.config["series"]:
        filter_id = series["filter_id"]

        chunks = client.get_available_chunks(
            filter_id
        )

        first = max(
            0,
            bisect_right(chunks, start_ms) - 1
        )

        last = bisect_left(chunks, end_ms)

        selected = chunks[first:last]

        print(
            f"{period} | "
            f"{series['energy_type']} | "
            f"{len(selected)} chunks"
        )

        for chunk_timestamp in selected:
            payload = client.get_chunk(
                filter_id,
                chunk_timestamp
            )

            for row in client.parse_chunk(
                payload,
                series,
                chunk_timestamp
            ):
                if start <= row["timestamp_utc"] < end:
                    if row["reported_value"] is not None:
                        row["reported_value"] = float(
                            row["reported_value"]
                        )

                    yield row
