"""
Load MillBrain CSVs into SQLite — incremental with audit trail.

Usage:
    python scripts/load_data.py           # incremental (default)
    python scripts/load_data.py --fresh   # drop & recreate DB
"""

import hashlib
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).parent.parent / "data"
DB_PATH  = DATA_DIR / "millbrain.db"

CSV_MAP = {
    "machines":    ("PdM_machines.csv",  None),
    "telemetry":   ("PdM_telemetry.csv", ["datetime"]),
    "errors":      ("PdM_errors.csv",    ["datetime"]),
    "maintenance": ("PdM_maint.csv",     ["datetime"]),
    "failures":    ("PdM_failures.csv",  ["datetime"]),
}

# Business / natural keys used by INSERT OR IGNORE for dedup.
NATURAL_KEYS = {
    "machines":    ["machineID"],
    "telemetry":   ["datetime", "machineID"],
    "errors":      ["datetime", "machineID", "errorID"],
    "maintenance": ["datetime", "machineID", "comp"],
    "failures":    ["datetime", "machineID", "failure"],
}

# Non-surrogate columns in CSV order — used for the INSERT select list.
TABLE_COLS = {
    "machines":    ["machineID", "model", "age"],
    "telemetry":   ["datetime", "machineID", "volt", "rotate", "pressure", "vibration"],
    "errors":      ["datetime", "machineID", "errorID"],
    "maintenance": ["datetime", "machineID", "comp"],
    "failures":    ["datetime", "machineID", "failure"],
}

LOAD_ORDER = ["machines", "telemetry", "errors", "maintenance", "failures"]

DDL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS machines (
    machineID   INTEGER PRIMARY KEY,
    model       TEXT    NOT NULL,
    age         INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS telemetry (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    datetime    TEXT    NOT NULL,
    machineID   INTEGER NOT NULL,
    volt        REAL,
    rotate      REAL,
    pressure    REAL,
    vibration   REAL,
    UNIQUE (datetime, machineID),
    FOREIGN KEY (machineID) REFERENCES machines(machineID)
);

CREATE TABLE IF NOT EXISTS errors (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    datetime    TEXT    NOT NULL,
    machineID   INTEGER NOT NULL,
    errorID     TEXT    NOT NULL,
    UNIQUE (datetime, machineID, errorID),
    FOREIGN KEY (machineID) REFERENCES machines(machineID)
);

CREATE TABLE IF NOT EXISTS maintenance (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    datetime    TEXT    NOT NULL,
    machineID   INTEGER NOT NULL,
    comp        TEXT    NOT NULL,
    UNIQUE (datetime, machineID, comp),
    FOREIGN KEY (machineID) REFERENCES machines(machineID)
);

CREATE TABLE IF NOT EXISTS failures (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    datetime    TEXT    NOT NULL,
    machineID   INTEGER NOT NULL,
    failure     TEXT    NOT NULL,
    UNIQUE (datetime, machineID, failure),
    FOREIGN KEY (machineID) REFERENCES machines(machineID)
);

CREATE TABLE IF NOT EXISTS load_audit (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    loaded_at     TEXT    NOT NULL,
    table_name    TEXT    NOT NULL,
    source_file   TEXT    NOT NULL,
    file_hash     TEXT    NOT NULL,
    rows_in_csv   INTEGER NOT NULL,
    rows_inserted INTEGER NOT NULL,
    rows_skipped  INTEGER NOT NULL
);
"""

INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_telemetry_machine_time ON telemetry   (machineID, datetime);",
    "CREATE INDEX IF NOT EXISTS idx_errors_machine_time    ON errors      (machineID, datetime);",
    "CREATE INDEX IF NOT EXISTS idx_maintenance_machine    ON maintenance  (machineID);",
    "CREATE INDEX IF NOT EXISTS idx_failures_machine       ON failures     (machineID);",
]


# ── helpers ───────────────────────────────────────────────────────────────────

def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65_536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_csv(name: str) -> tuple[pd.DataFrame, str]:
    filename, date_cols = CSV_MAP[name]
    path = DATA_DIR / filename
    file_hash = file_sha256(path)
    df = pd.read_csv(path, parse_dates=date_cols)
    if date_cols:
        for col in date_cols:
            # ISO-8601 strings sort correctly in SQLite text comparisons
            df[col] = df[col].dt.strftime("%Y-%m-%d %H:%M:%S")
    print(f"  Loaded {name:<12} {len(df):>8,} rows  ({filename})")
    return df, file_hash


def check_nulls(name: str, df: pd.DataFrame) -> int:
    total = int(df.isnull().sum().sum())
    if total:
        bad = df.isnull().sum()[lambda s: s > 0].to_dict()
        print(f"  [WARN]  nulls        {name:<12} {total} null value(s) — {bad}")
    else:
        print(f"  [OK]    nulls        {name:<12} no nulls")
    return total


def check_duplicates(name: str, df: pd.DataFrame, subset: list[str]) -> int:
    dupes = int(df.duplicated(subset=subset).sum())
    if dupes:
        print(f"  [WARN]  duplicates   {name:<12} {dupes} duplicate row(s) on {subset}")
    else:
        print(f"  [OK]    duplicates   {name:<12} no duplicates")
    return dupes


def check_referential_integrity(frames: dict[str, pd.DataFrame]) -> int:
    valid_ids = set(frames["machines"]["machineID"])
    issues = 0
    for name in ("errors", "maintenance", "failures", "telemetry"):
        orphans = set(frames[name]["machineID"]) - valid_ids
        if orphans:
            print(f"  [WARN]  ref integrity {name:<12} machineIDs not in machines — {sorted(orphans)}")
            issues += len(orphans)
        else:
            print(f"  [OK]    ref integrity {name:<12} all machineIDs valid")
    return issues


def schema_is_current(con: sqlite3.Connection) -> bool:
    """False when the DB is missing load_audit (pre-incremental schema)."""
    row = con.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='load_audit'"
    ).fetchone()
    return row is not None


def ensure_schema(con: sqlite3.Connection) -> None:
    con.executescript(DDL)
    for stmt in INDEXES:
        con.execute(stmt)
    con.commit()


def incremental_insert(
    con: sqlite3.Connection,
    table: str,
    df: pd.DataFrame,
) -> tuple[int, int]:
    """
    Load df into a temp table, then INSERT OR IGNORE into the real table.
    Returns (rows_inserted, rows_skipped).
    """
    temp     = f"_tmp_{table}"
    cols     = TABLE_COLS[table]
    col_list = ", ".join(cols)

    # Write only the columns we care about to the temp table
    df[cols].to_sql(temp, con, if_exists="replace", index=False)

    before = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    con.execute(
        f"INSERT OR IGNORE INTO {table} ({col_list}) SELECT {col_list} FROM {temp}"
    )
    after = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

    con.execute(f"DROP TABLE {temp}")

    inserted = after - before
    skipped  = len(df) - inserted
    return inserted, skipped


def write_audit(
    con: sqlite3.Connection,
    table: str,
    source_file: str,
    file_hash: str,
    rows_in_csv: int,
    rows_inserted: int,
    rows_skipped: int,
) -> None:
    loaded_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    con.execute(
        """INSERT INTO load_audit
               (loaded_at, table_name, source_file, file_hash,
                rows_in_csv, rows_inserted, rows_skipped)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (loaded_at, table, source_file, file_hash,
         rows_in_csv, rows_inserted, rows_skipped),
    )


# ── main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    fresh = "--fresh" in sys.argv

    print(f"\n{'='*62}")
    print("MillBrain — Data Loader")
    print(f"{'='*62}\n")

    # ── 1. Read CSVs ──────────────────────────────────────────────────────────
    print("Loading CSVs …")
    frames: dict[str, pd.DataFrame] = {}
    hashes: dict[str, str] = {}
    for name in LOAD_ORDER:
        frames[name], hashes[name] = load_csv(name)

    # ── 2. Data quality checks ────────────────────────────────────────────────
    print("\nData quality checks …")
    print(f"  {'Status':<8}  {'Check':<14} {'Table':<12} Result")
    print(f"  {'─'*8}  {'─'*14} {'─'*12} {'─'*30}")
    total_nulls = sum(check_nulls(n, df) for n, df in frames.items())
    total_dupes = sum(
        check_duplicates(name, frames[name], NATURAL_KEYS[name])
        for name in LOAD_ORDER
    )
    ri_issues = check_referential_integrity(frames)
    summary = "All checks passed." if (total_nulls == 0 and total_dupes == 0 and ri_issues == 0) \
              else f"Issues found — nulls:{total_nulls}  dupes:{total_dupes}  ref_integrity:{ri_issues}"
    print(f"\n  Summary: {summary}")

    # ── 3. Open / (re)create DB ───────────────────────────────────────────────
    if fresh and DB_PATH.exists():
        DB_PATH.unlink()
        print("\n[--fresh] Dropped existing database.")

    is_new_db = not DB_PATH.exists()
    con = sqlite3.connect(DB_PATH)

    if not is_new_db and not schema_is_current(con):
        print("\n[MIGRATE] Old schema detected — recreating database.")
        con.close()
        DB_PATH.unlink()
        con = sqlite3.connect(DB_PATH)
        is_new_db = True

    mode = "Creating fresh" if is_new_db else "Updating (incremental)"
    print(f"\n{mode} database → {DB_PATH}")
    ensure_schema(con)

    # ── 4. Incremental inserts ────────────────────────────────────────────────
    print(f"\n  {'Table':<12}  {'CSV rows':>9}  {'Inserted':>9}  {'Skipped':>9}")
    print(f"  {'─'*12}  {'─'*9}  {'─'*9}  {'─'*9}")

    for name in LOAD_ORDER:
        df = frames[name]
        inserted, skipped = incremental_insert(con, name, df)
        write_audit(
            con, name, CSV_MAP[name][0], hashes[name],
            len(df), inserted, skipped,
        )
        print(f"  {name:<12}  {len(df):>9,}  {inserted:>9,}  {skipped:>9,}")

    con.commit()

    # ── 5. Final row counts ───────────────────────────────────────────────────
    print(f"\nDatabase row counts:")
    for name in LOAD_ORDER:
        (count,) = con.execute(f"SELECT COUNT(*) FROM {name}").fetchone()
        print(f"  {name:<12}  {count:>8,}")

    # ── 6. Audit tail ─────────────────────────────────────────────────────────
    print(f"\nAudit log (last 5 records):")
    print(f"  {'loaded_at (UTC)':<20}  {'table':<12}  {'in_csv':>7}  "
          f"{'inserted':>8}  {'skipped':>8}  file_hash[:12]")
    rows = con.execute(
        "SELECT loaded_at, table_name, rows_in_csv, rows_inserted, rows_skipped, file_hash "
        "FROM load_audit ORDER BY id DESC LIMIT 5"
    ).fetchall()
    for r in reversed(rows):
        print(f"  {r[0]:<20}  {r[1]:<12}  {r[2]:>7,}  {r[3]:>8,}  {r[4]:>8,}  {r[5][:12]}")

    (audit_total,) = con.execute("SELECT COUNT(*) FROM load_audit").fetchone()
    print(f"\n  Total audit records so far: {audit_total}")

    con.close()
    print(f"\nDone.\n")


if __name__ == "__main__":
    main()
