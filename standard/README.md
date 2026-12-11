# JERCO schedule CSV v1

Output `standard/results.csv` contains one record per native schedule row. The producer for this repository is `sky-tvguide`. Generate it from a native snapshot with `python3 scripts/export_standard_csv.py sports_2026-11-28.csv`. The scheduled job uses the current multi-day guide file.

The initial example in this branch was generated from `sports_2026-11-28.csv`. Its guide date is 28 November 2026. Check the row dates and native scrape status before using it as a current schedule.

## Wire format

UTF-8 CSV, comma delimiter, CRLF records, double-quoted fields when required. Header order is part of version 1.

```csv
schema_version,source,source_event_id,title,sport,competition,home,away,venue,start_utc,end_utc,date_wita,time_wita,end_date_wita,end_time_wita,channels,is_live,live_status_raw,event_url,source_status,verification_status,verified_at_utc
```

- `schema_version` = 1. `source` is the existing aggregator source ID. `source_event_id` is the native identifier when supplied. Multiple programme slots may represent one match.
- `title`, `sport`, `competition`, `home`, `away`, `venue` preserve source labels. Single-competitor sports and EPG programmes can have empty participant fields.
- UTC instants use ISO 8601 with Z. WITA dates use YYYY-MM-DD and clocks use 24-hour HH:MM at UTC+08:00. End columns contain an explicit source end only. A missing end stays empty.
- `channels` lists source channel labels in order, separated by ` | `. Country prefixes identify the channel market. Empty means no channel supplied.
- `is_live` is the source's broadcast flag (true, false, or empty for unknown). `live_status_raw` preserves its original value. A live-labelled future programme is scheduled for live broadcast.
- `event_url` carries the source's event or listing URL when supplied. `source_status`, `verification_status` and `verified_at_utc` preserve native freshness, verification and observation metadata when available.
- The exporter fails on malformed rows, missing titles, invalid starts or nonpositive durations and replaces the previous file only after successful validation.
