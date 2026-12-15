from pathlib import Path

import dlt

from ingestion.smard_resources import smard_sample


def main():
    output_dir = Path(
        "data/dlt_pilot"
    ).resolve()

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    pipeline = dlt.pipeline(
        pipeline_name="german_energy_local_pilot",
        pipelines_dir=str(
            Path("data/dlt_state").resolve()
        ),
        destination=dlt.destinations.filesystem(
            bucket_url=output_dir.as_uri()
        ),
        dataset_name="german_energy_pilot",
    )

    load_info = pipeline.run(
        smard_sample(),
        loader_file_format="parquet",
    )

    print(load_info)

    print("\nPipeline:", pipeline.pipeline_name)
    print("Dataset:", pipeline.dataset_name)
    print("Output directory:", output_dir)
    print("Row counts:", pipeline.last_trace.last_normalize_info)


if __name__ == "__main__":
    main()
