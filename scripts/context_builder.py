"""
MillBrain — Context Builder

Given a machineID and errorID, queries the DB and assembles a structured
briefing package the LLM can reason over.  Imports confidence.py for scoring.

Usage (demo):  python scripts/context_builder.py [machineID] [errorID]
               python scripts/context_builder.py 1 error1
"""

import sqlite3
import sys
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from confidence import (
    AVG_REPLACEMENT_DAYS,
    COMPS,
    SENSOR_NORMALS,
    ComponentRisk,
    score_components,
    _sensor_bonus,
)

DATA_DIR = Path(__file__).parent.parent / "data"
DB_PATH  = DATA_DIR / "millbrain.db"
SENSORS  = ["volt", "rotate", "pressure", "vibration"]


# ── result dataclass ──────────────────────────────────────────────────────────

@dataclass
class MachineContext:
    machine_id:     int
    model:          str
    age:            int
    trigger_error:  str
    as_of:          str                      # ISO datetime string

    errors_24h:       list[dict]             # [{datetime, errorID}, ...]
    errors_7d:        list[dict]
    trigger_count_6h: int                    # how many times trigger fired in last 6 h

    latest_sensors:   dict[str, float]       # {sensor: averaged value}
    sensor_anomalies: list[str]              # human-readable anomaly descriptions

    last_replacements: dict[str, Optional[dict]]  # {comp: {date, days_ago} | None}
    recent_failures:   list[dict]            # [{datetime, failure}, ...] last 5

    component_risks: list[ComponentRisk]     # sorted by confidence desc

    @property
    def top_risk(self) -> Optional[ComponentRisk]:
        return self.component_risks[0] if self.component_risks else None

    def format_for_prompt(self) -> str:
        """Render the full context as structured text for the LLM prompt."""
        L: list[str] = []
        w = L.append

        w("=" * 62)
        w("MACHINE CONTEXT REPORT")
        w("=" * 62)
        w(f"Machine ID  : {self.machine_id}")
        w(f"Model       : {self.model}")
        w(f"Age         : {self.age} years")
        w(f"Trigger     : {self.trigger_error}")
        w(f"As of       : {self.as_of}")

        # ── recent error activity ──────────────────────────────────────────
        w("")
        w("RECENT ERROR ACTIVITY")
        if self.errors_24h:
            counts = Counter(e["errorID"] for e in self.errors_24h)
            w("  Last 24h : " + "  ".join(f"{k} ×{v}" for k, v in sorted(counts.items())))
        else:
            w("  Last 24h : none")

        if self.errors_7d:
            counts7 = Counter(e["errorID"] for e in self.errors_7d)
            w("  Last  7d : " + "  ".join(f"{k} ×{v}" for k, v in sorted(counts7.items())))
        else:
            w("  Last  7d : none")

        w(f"  {self.trigger_error} fired {self.trigger_count_6h}× in the last 6 h")

        # ── sensor readings ────────────────────────────────────────────────
        w("")
        w("SENSOR READINGS  (avg of last 3 readings)")
        normals = SENSOR_NORMALS.get(self.model, {})
        for sensor in SENSORS:
            val = self.latest_sensors.get(sensor)
            if val is None:
                w(f"  {sensor:<12} N/A")
                continue
            lo, hi = normals.get(sensor, (None, None))
            if lo and val < lo:
                status = f"BELOW NORMAL  [p5={lo:.1f}]"
            elif hi and val > hi:
                status = f"ABOVE NORMAL  [p95={hi:.1f}]"
            else:
                status = "normal"
            w(f"  {sensor:<12} {val:>8.2f}   {status}")

        # ── maintenance status ─────────────────────────────────────────────
        w("")
        w("MAINTENANCE STATUS")
        for comp in COMPS:
            info = self.last_replacements.get(comp)
            avg  = AVG_REPLACEMENT_DAYS[comp]
            if info is None:
                w(f"  {comp} : no replacement history  [avg cycle: {avg:.0f}d]")
            else:
                days      = info["days_ago"]
                overdue   = days - avg
                if overdue > 0:
                    tag = f"OVERDUE by {overdue:.0f}d"
                elif overdue > -10:
                    tag = "due soon"
                else:
                    tag = "on schedule"
                w(f"  {comp} : last replaced {info['date']}  ({days}d ago)  —  {tag}  [avg: {avg:.0f}d]")

        # ── component risk table ───────────────────────────────────────────
        w("")
        w("COMPONENT RISK ASSESSMENT")
        w(f"  {'Component':<10} {'Confidence':>11}  {'Level':<10}  Explanation")
        w("  " + "─" * 58)
        for r in self.component_risks:
            w(f"  {r.component:<10} {r.confidence_pct:>10}   {r.level:<10}  {r.explain()}")

        # ── failure history ────────────────────────────────────────────────
        w("")
        w("FAILURE HISTORY  (this machine, most recent first)")
        if self.recent_failures:
            for f in self.recent_failures:
                w(f"  {f['datetime']}   {f['failure']}")
        else:
            w("  No recorded failures.")

        # ── summary line ───────────────────────────────────────────────────
        w("")
        w("─" * 62)
        if self.top_risk:
            w(f"ASSESSMENT : {self.top_risk.level}  ({self.top_risk.confidence_pct})  "
              f"—  {self.top_risk.component} failure most likely")
        if self.sensor_anomalies:
            w("ANOMALIES  : " + " | ".join(self.sensor_anomalies))
        w("=" * 62)

        return "\n".join(L)


# ── DB queries ────────────────────────────────────────────────────────────────

def _default_as_of(con: sqlite3.Connection) -> str:
    """Use the latest error timestamp in the DB as a stand-in for 'now'."""
    row = con.execute("SELECT MAX(datetime) FROM errors").fetchone()
    return row[0] or datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def build_context(
    machine_id:    int,
    trigger_error: str,
    as_of:         Optional[str] = None,
    db_path:       Path = DB_PATH,
) -> MachineContext:
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row

    if as_of is None:
        as_of = _default_as_of(con)

    as_of_dt = datetime.fromisoformat(as_of)
    dt_24h   = (as_of_dt - timedelta(hours=24)).strftime("%Y-%m-%d %H:%M:%S")
    dt_7d    = (as_of_dt - timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")
    dt_6h    = (as_of_dt - timedelta(hours=6)).strftime("%Y-%m-%d %H:%M:%S")

    # ── machine profile ────────────────────────────────────────────────────
    row = con.execute(
        "SELECT machineID, model, age FROM machines WHERE machineID = ?",
        (machine_id,),
    ).fetchone()
    if row is None:
        con.close()
        raise ValueError(f"Machine {machine_id} not found in database.")
    model = row["model"]
    age   = row["age"]

    # ── recent errors ──────────────────────────────────────────────────────
    errors_24h = [
        dict(r) for r in con.execute(
            "SELECT datetime, errorID FROM errors "
            "WHERE machineID = ? AND datetime >= ? ORDER BY datetime DESC",
            (machine_id, dt_24h),
        ).fetchall()
    ]
    errors_7d = [
        dict(r) for r in con.execute(
            "SELECT datetime, errorID FROM errors "
            "WHERE machineID = ? AND datetime >= ? ORDER BY datetime DESC",
            (machine_id, dt_7d),
        ).fetchall()
    ]
    trigger_count_6h = con.execute(
        "SELECT COUNT(*) FROM errors "
        "WHERE machineID = ? AND errorID = ? AND datetime >= ?",
        (machine_id, trigger_error, dt_6h),
    ).fetchone()[0]

    # ── sensor readings (avg of last 3 for stability) ──────────────────────
    sensor_rows = con.execute(
        "SELECT volt, rotate, pressure, vibration FROM telemetry "
        "WHERE machineID = ? AND datetime <= ? ORDER BY datetime DESC LIMIT 3",
        (machine_id, as_of),
    ).fetchall()

    latest_sensors: dict[str, float] = {}
    for sensor in SENSORS:
        vals = [r[sensor] for r in sensor_rows if r[sensor] is not None]
        if vals:
            latest_sensors[sensor] = sum(vals) / len(vals)

    _, sensor_anomalies = _sensor_bonus(latest_sensors, model, cap=999)

    # ── maintenance history ────────────────────────────────────────────────
    maint_rows = con.execute(
        "SELECT comp, MAX(datetime) as last_date "
        "FROM maintenance WHERE machineID = ? AND datetime <= ? GROUP BY comp",
        (machine_id, as_of),
    ).fetchall()

    last_replacements: dict[str, Optional[dict]] = {c: None for c in COMPS}
    for r in maint_rows:
        last_dt = datetime.fromisoformat(r["last_date"])
        days_ago = (as_of_dt - last_dt).days
        last_replacements[r["comp"]] = {
            "date":     r["last_date"][:10],
            "days_ago": days_ago,
        }

    # ── failure history ────────────────────────────────────────────────────
    recent_failures = [
        dict(r) for r in con.execute(
            "SELECT datetime, failure FROM failures "
            "WHERE machineID = ? AND datetime <= ? ORDER BY datetime DESC LIMIT 5",
            (machine_id, as_of),
        ).fetchall()
    ]

    con.close()

    # ── confidence scoring ─────────────────────────────────────────────────
    active_errors = [e["errorID"] for e in errors_24h]

    component_risks = score_components(
        active_errors          = active_errors,
        trigger_error          = trigger_error,
        trigger_count_6h       = trigger_count_6h,
        days_since_replacement = {
            c: (info["days_ago"] if info else None)
            for c, info in last_replacements.items()
        },
        sensor_readings = latest_sensors,
        model           = model,
    )

    return MachineContext(
        machine_id       = machine_id,
        model            = model,
        age              = age,
        trigger_error    = trigger_error,
        as_of            = as_of,
        errors_24h       = errors_24h,
        errors_7d        = errors_7d,
        trigger_count_6h = trigger_count_6h,
        latest_sensors   = latest_sensors,
        sensor_anomalies = sensor_anomalies,
        last_replacements= last_replacements,
        recent_failures  = recent_failures,
        component_risks  = component_risks,
    )


# ── demo ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    machine_id    = int(sys.argv[1])    if len(sys.argv) > 1 else 1
    trigger_error = sys.argv[2]         if len(sys.argv) > 2 else "error1"
    as_of         = sys.argv[3]         if len(sys.argv) > 3 else None

    print(f"\nBuilding context for machine {machine_id}, trigger={trigger_error} …\n")
    ctx = build_context(machine_id, trigger_error, as_of)
    print(ctx.format_for_prompt())
