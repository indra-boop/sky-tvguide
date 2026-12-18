"""Collect the longest contiguous, fully validated NZ guide prefix.

A future incomplete programme can shorten the requested window; it never
causes a partial guide to be published or an invented programme to appear.
All other failures, including early gaps, remain fail-closed.
"""
import argparse
import os
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

import scrape_sky_sports_guide as sky
from ingest_window_to_dashboard import plan_batches, DEFAULT_MIN_ROWS

REQUESTED_WITA_DAYS = 8
MIN_COMPLETE_WITA_DAYS = 3


def collect_window(start: date, output_dir: Path, *, debug: bool = False,
                   min_rows: int = DEFAULT_MIN_ROWS) -> tuple[Path, int, str]:
    group = sky._find_sports_group_id(debug=debug)
    expected_channels: set[str] = set()
    rows = []
    completed_guides = 0
    degraded = ""
    for offset in range(REQUESTED_WITA_DAYS + 1):
        guide = start + timedelta(days=offset)
        try:
            daily = sky._scrape_day(group, guide, debug=debug,
                                    expected_channel_ids=expected_channels)
        except sky.IncompleteProgrammeError as error:
            # One extra complete NZ guide day is required for the final WITA
            # evening; never publish the broken day or use its partial rows.
            if completed_guides - 1 < MIN_COMPLETE_WITA_DAYS:
                raise
            degraded = str(error)
            break
        rows.extend(daily)
        completed_guides += 1

    wita_days = completed_guides - 1
    last = start + timedelta(days=wita_days)
    name = f"sports_{start.isoformat()}_to_{last.isoformat()}.csv"
    output_dir.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output_dir) as tmp:
        candidate = Path(tmp) / name
        sky._write_csv(str(candidate), rows)
        # Same date, unique-slot, timestamp, conflict and batch-size checks as
        # production ingest. A failed validation leaves existing files intact.
        plan_batches(str(candidate), start, wita_days, min_rows_per_guide=min_rows)
        destination = output_dir / name
        os.replace(candidate, destination)
    return destination, wita_days, degraded


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-date", type=date.fromisoformat, required=True)
    parser.add_argument("--github-env", type=Path, required=True)
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()
    try:
        path, days, degraded = collect_window(
            args.start_date, Path.cwd(), debug=args.debug,
            min_rows=int(os.environ.get("MINIMUM_INGEST_ROWS", DEFAULT_MIN_ROWS)),
        )
    except Exception as error:
        sky._save_failure_artifact(error)
        raise
    if degraded:
        print(f"::warning title=Sky EPG horizon shortened::"
              f"Validated {days}/{REQUESTED_WITA_DAYS} complete WITA days. "
              f"First incomplete NZ guide: {degraded}")
    print(f"Validated {days} complete WITA days in {path.name}")
    with args.github_env.open("a", encoding="utf-8") as output:
        output.write(f"SKY_WINDOW_CSV={path.name}\n")
        output.write(f"SKY_WINDOW_DAYS={days}\n")
        output.write(f"SKY_WINDOW_DEGRADED={'true' if degraded else 'false'}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
