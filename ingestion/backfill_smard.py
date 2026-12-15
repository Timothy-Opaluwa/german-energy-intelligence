import argparse
from datetime import date
from time import perf_counter

from ingestion.run_monthly_smard import run_month
from warehouse.load_smard_month import load_month


def iter_months(start, end):
    current = date.fromisoformat(f"{start}-01")
    final = date.fromisoformat(f"{end}-01")

    if current > final:
        raise ValueError("Start must not exceed end")

    while current <= final:
        yield current.strftime("%Y-%m")

        if current.month == 12:
            current = date(
                current.year + 1, 1, 1
            )
        else:
            current = date(
                current.year,
                current.month + 1,
                1
            )


def backfill(start, end, apply=False):
    periods = list(iter_months(start, end))

    print("Historical SMARD backfill")
    print("Start:", start)
    print("End:", end)
    print("Monthly batches:", len(periods))

    if not apply:
        print("\nDRY RUN - no data will be written")

        for period in periods:
            print("Planned:", period)

        return

    started = perf_counter()
    completed = []

    for index, period in enumerate(periods, 1):
        print("\n" + "=" * 65)
        print(
            f"Processing {index}/{len(periods)}: "
            f"{period}"
        )
        print("=" * 65)

        try:
            run_month(period)
            load_month(period)

        except Exception as error:
            print("\nFailed period:", period)
            print("Completed periods:", completed)
            print("Error:", error)
            raise

        completed.append(period)

        print("Completed:", period)

    elapsed = perf_counter() - started

    print("\n" + "=" * 65)
    print("Historical backfill: SUCCESS")
    print("Completed months:", len(completed))
    print("First month:", completed[0])
    print("Last month:", completed[-1])
    print(
        "Elapsed minutes:",
        round(elapsed / 60, 2)
    )


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--start", required=True)
    parser.add_argument("--end", required=True)

    parser.add_argument(
        "--apply",
        action="store_true",
        help="Execute extraction and cloud publication",
    )

    args = parser.parse_args()

    backfill(
        args.start,
        args.end,
        args.apply,
    )


if __name__ == "__main__":
    main()
