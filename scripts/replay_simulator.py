#!/usr/bin/env python3
"""
replay_simulator.py — Feed historical PdM data into live_telemetry / live_errors
one simulated hour at a time, as if sensor readings and error events are arriving live.

The OpenClaw heartbeat skill (monitor_errors) polls live_errors for new events.

TOP 5 DEMO STARTING POINTS
  Recommended: start 2 days before the busy period so the agent has context to work with.

  1. --start-time "2015-01-17 00:00:00"
     Leads into 2015-01-19: 23 errors, 23 nearby failures, all 5 error types, 18 machines

  2. --start-time "2015-10-14 00:00:00"
     Leads into 2015-10-16: 20 errors, 20 nearby failures, all 5 error types, 16 machines

  3. --start-time "2015-03-29 00:00:00"
     Leads into 2015-03-31: 20 errors, 21 nearby failures, all 5 error types, 14 machines

  4. --start-time "2015-08-03 00:00:00"
     Leads into 2015-08-05: 20 errors, 16 nearby failures, 18 machines

  5. --start-time "2015-07-27 00:00:00"
     Leads into 2015-07-29: 20 errors, 12 nearby failures, 18 machines

  NOTE: The dataset has a known 6am batch-timestamp artefact (~1,100 errors at 06:00
  vs ~110 at other hours). These are not real operational events — the simulator
  inserts them faithfully, but the monitor_errors skill should not alert on them
  without cross-checking sensor data.

Usage:
    python scripts/replay_simulator.py
    python scripts/replay_simulator.py --start-time "2015-01-17 00:00:00"
    python scripts/replay_simulator.py --fast --start-time "2015-01-17 00:00:00"
    python scripts/replay_simulator.py --reset --start-time "2015-10-14 00:00:00"
    python scripts/replay_simulator.py --interval 10
"""

import argparse
import csv
import sqlite3
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Write to the workspace copy so the OpenClaw container can see live updates.
# The container mounts ~/.openclaw/workspace/ at /home/node/.openclaw/workspace/.
DB_PATH = Path.home() / ".openclaw" / "workspace" / "millbrain.db"
if not DB_PATH.exists():
    DB_PATH = ROOT / "data" / "millbrain.db"
TELEMETRY_CSV = ROOT / "data" / "PdM_telemetry.csv"
ERRORS_CSV = ROOT / "data" / "PdM_errors.csv"

DEFAULT_INTERVAL = 60
FAST_INTERVAL = 5

DEMO_POINTS = [
    ("2015-01-17 00:00:00", "→ 2015-01-19: 23 errors, 23 failures, 18 machines, all error types"),
    ("2015-10-14 00:00:00", "→ 2015-10-16: 20 errors, 20 failures, 16 machines, all error types"),
    ("2015-03-29 00:00:00", "→ 2015-03-31: 20 errors, 21 failures, 14 machines, all error types"),
    ("2015-08-03 00:00:00", "→ 2015-08-05: 20 errors, 16 failures, 18 machines"),
    ("2015-07-27 00:00:00", "→ 2015-07-29: 20 errors, 12 failures, 18 machines"),
]


def parse_args():
    p = argparse.ArgumentParser(
        description="MillBrain replay simulator — feed historical data into live tables.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument(
        "--start-time", default=None,
        help='ISO datetime to start from, e.g. "2015-01-17 00:00:00". '
             'Implies --reset (clears live tables).',
    )
    p.add_argument(
        "--interval", type=int, default=DEFAULT_INTERVAL,
        help=f"Seconds to wait between cycles (default: {DEFAULT_INTERVAL})",
    )
    p.add_argument(
        "--fast", action="store_true",
        help=f"Insert one hour every {FAST_INTERVAL}s regardless of --interval",
    )
    p.add_argument(
        "--reset", action="store_true",
        help="Drop and recreate live tables before starting",
    )
    return p.parse_args()


def print_demo_points():
    print("=" * 68)
    print("TOP 5 DEMO STARTING POINTS")
    print("=" * 68)
    for i, (ts, desc) in enumerate(DEMO_POINTS, 1):
        print(f"  {i}. {ts}  {desc}")
    print()
    print('  Example: python scripts/replay_simulator.py --fast \\')
    print('             --start-time "2015-01-17 00:00:00"')
    print()
    print("  NOTE: 6am hours have a batch-timestamp artefact — ~1,100 errors")
    print("        fire at 06:00 daily. Not real events; cross-check sensors.")
    print("=" * 68)
    print()


def setup_live_tables(conn, reset: bool):
    if reset:
        conn.execute("DROP TABLE IF EXISTS live_telemetry")
        conn.execute("DROP TABLE IF EXISTS live_errors")
        conn.commit()
        print("Live tables cleared.")

    conn.executescript("""
        CREATE TABLE IF NOT EXISTS live_telemetry (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            datetime  TEXT    NOT NULL,
            machineID INTEGER NOT NULL,
            volt      REAL,
            rotate    REAL,
            pressure  REAL,
            vibration REAL
        );
        CREATE TABLE IF NOT EXISTS live_errors (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            datetime  TEXT    NOT NULL,
            machineID INTEGER NOT NULL,
            errorID   TEXT    NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_lt_dt  ON live_telemetry (datetime);
        CREATE INDEX IF NOT EXISTS idx_lt_mid ON live_telemetry (machineID, datetime);
        CREATE INDEX IF NOT EXISTS idx_le_dt  ON live_errors (datetime);
        CREATE INDEX IF NOT EXISTS idx_le_mid ON live_errors (machineID, datetime);
    """)
    conn.commit()


def get_last_inserted_hour(conn) -> str | None:
    row = conn.execute("SELECT MAX(datetime) FROM live_telemetry").fetchone()
    if row and row[0]:
        return row[0][:13]  # 'YYYY-MM-DD HH'
    return None


def load_csv_by_hour(csv_path: Path, value_cols: list[str]) -> dict:
    """
    Returns dict: hour_str ('YYYY-MM-DD HH') → list of row dicts.
    Reads the file once and groups entirely in memory (~876K rows fit fine).
    """
    hours: dict = defaultdict(list)
    with open(csv_path, newline="") as fh:
        for row in csv.DictReader(fh):
            hour = row["datetime"][:13]
            entry = {"datetime": row["datetime"], "machineID": int(row["machineID"])}
            for col in value_cols:
                entry[col] = row[col]
            hours[hour].append(entry)
    return hours


def format_error_summary(errors: list) -> str:
    parts = [f"{e['errorID']} on Machine {e['machineID']}" for e in errors[:5]]
    if len(errors) > 5:
        parts.append(f"+{len(errors) - 5} more")
    return ", ".join(parts)


def run(args):
    interval = FAST_INTERVAL if args.fast else args.interval

    print(f"DB           : {DB_PATH}")
    print(f"Cycle interval: {interval}s {'(fast mode)' if args.fast else ''}")
    print()

    print("Loading telemetry CSV ... ", end="", flush=True)
    telem_by_hour = load_csv_by_hour(TELEMETRY_CSV, ["volt", "rotate", "pressure", "vibration"])
    telem_total = sum(len(v) for v in telem_by_hour.values())
    print(f"{telem_total:,} rows across {len(telem_by_hour)} hours", flush=True)

    print("Loading errors CSV    ... ", end="", flush=True)
    errors_by_hour = load_csv_by_hour(ERRORS_CSV, ["errorID"])
    errors_total = sum(len(v) for v in errors_by_hour.values())
    print(f"{errors_total:,} rows across {len(errors_by_hour)} hours", flush=True)
    print()

    all_hours = sorted(set(telem_by_hour) | set(errors_by_hour))

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")

    # --start-time always implies a reset so we start clean
    do_reset = args.reset or (args.start_time is not None)
    setup_live_tables(conn, reset=do_reset)

    # Determine start hour
    if args.start_time:
        start_hour = args.start_time[:13]
        print(f"Starting from  : {start_hour}:00 (as requested)")
    else:
        last = get_last_inserted_hour(conn)
        if last:
            # Resume from the hour after the last one already inserted
            remaining = [h for h in all_hours if h > last]
            start_hour = remaining[0] if remaining else all_hours[-1]
            print(f"Resuming from  : {start_hour}:00  (last inserted: {last}:00)")
        else:
            start_hour = all_hours[0]
            print(f"Starting from  : {start_hour}:00 (beginning of dataset)")

    hours_to_replay = [h for h in all_hours if h >= start_hour]
    print(f"Hours to replay: {len(hours_to_replay):,}  (of {len(all_hours):,} total)")
    print()

    try:
        for hour in hours_to_replay:
            t_rows = telem_by_hour.get(hour, [])
            e_rows = errors_by_hour.get(hour, [])

            if t_rows:
                conn.executemany(
                    "INSERT INTO live_telemetry "
                    "(datetime, machineID, volt, rotate, pressure, vibration) "
                    "VALUES (?,?,?,?,?,?)",
                    [
                        (r["datetime"], r["machineID"],
                         r["volt"], r["rotate"], r["pressure"], r["vibration"])
                        for r in t_rows
                    ],
                )
            if e_rows:
                conn.executemany(
                    "INSERT INTO live_errors (datetime, machineID, errorID) VALUES (?,?,?)",
                    [(r["datetime"], r["machineID"], r["errorID"]) for r in e_rows],
                )
            conn.commit()

            err_detail = f" ({format_error_summary(e_rows)})" if e_rows else ""
            print(
                f"Inserted hour {hour}:00 | "
                f"Telemetry rows: {len(t_rows):>3} | "
                f"Errors: {len(e_rows)}{err_detail}",
                flush=True,
            )

            time.sleep(interval)

    except KeyboardInterrupt:
        print("\nStopped. Live tables retain all rows inserted so far.")
    finally:
        conn.close()


if __name__ == "__main__":
    print_demo_points()
    args = parse_args()
    run(args)
