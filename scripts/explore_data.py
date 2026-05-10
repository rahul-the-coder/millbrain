"""
MillBrain — Data Exploration
Analyzes millbrain.db and writes docs/data_exploration_summary.md.

Usage: python scripts/explore_data.py
"""

import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).parent.parent / "data"
DOCS_DIR = Path(__file__).parent.parent / "docs"
DB_PATH  = DATA_DIR / "millbrain.db"
MD_PATH  = DOCS_DIR / "data_exploration_summary.md"

SENSORS = ["volt", "rotate", "pressure", "vibration"]
MODELS  = ["model1", "model2", "model3", "model4"]
ERRORS  = ["error1", "error2", "error3", "error4", "error5"]
COMPS   = ["comp1", "comp2", "comp3", "comp4"]
MONTH_NAMES = {1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",
               7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"}

_lines: list[str] = []


def emit(text: str = "") -> None:
    print(text)
    _lines.append(text)


def hr(char: str = "─", width: int = 70) -> str:
    return char * width


# ── data loading ──────────────────────────────────────────────────────────────

def load_data(con: sqlite3.Connection) -> dict:
    emit("Loading tables from database …")

    # Only pull columns needed for sensor stats — avoids loading datetime for 876k rows
    telemetry = pd.read_sql_query(
        "SELECT t.machineID, t.volt, t.rotate, t.pressure, t.vibration, m.model "
        "FROM telemetry t JOIN machines m ON t.machineID = m.machineID",
        con,
    )
    emit(f"  telemetry    {len(telemetry):>8,} rows")

    errors = pd.read_sql_query("SELECT * FROM errors", con)
    errors["datetime"] = pd.to_datetime(errors["datetime"])
    emit(f"  errors       {len(errors):>8,} rows")

    maint = pd.read_sql_query(
        "SELECT * FROM maintenance ORDER BY machineID, comp, datetime", con
    )
    maint["datetime"] = pd.to_datetime(maint["datetime"])
    emit(f"  maintenance  {len(maint):>8,} rows")

    failures = pd.read_sql_query("SELECT * FROM failures", con)
    failures["datetime"] = pd.to_datetime(failures["datetime"])
    emit(f"  failures     {len(failures):>8,} rows")

    machines = pd.read_sql_query("SELECT * FROM machines", con)
    emit(f"  machines     {len(machines):>8,} rows")

    return dict(
        telemetry=telemetry, errors=errors, maint=maint,
        failures=failures, machines=machines,
    )


# ── section 1: sensor ranges per model ───────────────────────────────────────

def section_sensor_ranges(telemetry: pd.DataFrame) -> None:
    emit(f"\n{hr('=')}")
    emit("## 1. SENSOR RANGES PER MODEL TYPE")
    emit(hr("="))
    emit("Normal operating envelopes — use these as baselines in equipment spec docs.\n")

    for sensor in SENSORS:
        emit(f"### {sensor.upper()}")
        emit(f"  {'Model':<10} {'Mean':>8} {'Std':>8} {'Min':>8} "
             f"{'p5':>8} {'p95':>8} {'Max':>8}")
        emit(f"  {hr('─', 62)}")
        grp = telemetry.groupby("model")[sensor]
        stats = grp.agg(
            mean="mean", std="std", min="min", max="max",
            p5=lambda x: x.quantile(0.05),
            p95=lambda x: x.quantile(0.95),
        )
        for model in MODELS:
            if model not in stats.index:
                continue
            r = stats.loc[model]
            emit(f"  {model:<10} {r['mean']:>8.2f} {r['std']:>8.2f} {r['min']:>8.2f} "
                 f"{r['p5']:>8.2f} {r['p95']:>8.2f} {r['max']:>8.2f}")
        emit("")


# ── section 2: error frequency ────────────────────────────────────────────────

def section_error_frequency(errors: pd.DataFrame) -> None:
    emit(f"\n{hr('=')}")
    emit("## 2. ERROR FREQUENCY")
    emit(hr("="))

    counts = errors["errorID"].value_counts().sort_index()
    total  = len(errors)

    emit(f"\n  Total errors logged: {total:,}\n")
    emit(f"  {'ErrorID':<10} {'Count':>8} {'% of total':>12} {'Rank'}")
    emit(f"  {hr('─', 38)}")
    for rank, (err, cnt) in enumerate(counts.sort_values(ascending=False).items(), 1):
        tag = "  ← most common" if rank == 1 else ("  ← least common" if rank == len(counts) else "")
        emit(f"  {err:<10} {cnt:>8,} {cnt/total*100:>11.1f}%   #{rank}{tag}")

    # Average errors per machine per month
    errors["ym"] = errors["datetime"].dt.to_period("M")
    mm = errors.groupby(["machineID", "ym"]).size()
    emit(f"\n  Avg errors per machine per month (all types): {mm.mean():.2f}")

    emit(f"\n  Breakdown by error type:")
    emit(f"  {'ErrorID':<10} {'Avg/machine/month':>20}")
    emit(f"  {hr('─', 32)}")
    for err in ERRORS:
        sub_mm = errors[errors["errorID"] == err].groupby(["machineID", "ym"]).size()
        emit(f"  {err:<10} {sub_mm.mean():>20.3f}")


# ── section 3: error-to-failure correlation ───────────────────────────────────

def section_error_failure_correlation(
    errors: pd.DataFrame, failures: pd.DataFrame
) -> None:
    emit(f"\n{hr('=')}")
    emit("## 3. ERROR-TO-FAILURE CORRELATION  (24 h pre-failure window)")
    emit(hr("="))
    emit("Use this to write 'early warning signs' sections in troubleshooting guides.\n")

    # Assign a unique ID to each failure event so we can count distinct failures
    f = failures.copy().reset_index(drop=True)
    f["fail_id"] = f.index

    # Merge on machineID → cross-product of each machine's failures × errors
    merged = f.merge(errors, on="machineID", suffixes=("_fail", "_err"))
    merged["hours_before"] = (
        merged["datetime_fail"] - merged["datetime_err"]
    ).dt.total_seconds() / 3600

    precursors = merged[
        (merged["hours_before"] >= 0) & (merged["hours_before"] <= 24)
    ]

    for comp in COMPS:
        comp_fails = f[f["failure"] == comp]
        n_failures  = len(comp_fails)
        comp_prec   = precursors[precursors["failure"] == comp]

        emit(f"### {comp}  ({n_failures} total failures)")

        if comp_prec.empty:
            emit("  No errors logged in 24 h before any of these failures.\n")
            continue

        emit(f"  {'ErrorID':<10} {'Occurrences':>13} {'Failures preceded':>18} {'% of failures':>15}")
        emit(f"  {hr('─', 60)}")

        err_occ = comp_prec["errorID"].value_counts()
        for err, occ in err_occ.items():
            n_preceded = comp_prec[comp_prec["errorID"] == err]["fail_id"].nunique()
            pct        = n_preceded / n_failures * 100
            emit(f"  {err:<10} {occ:>13,} {n_preceded:>18} {pct:>14.1f}%")

        # Failures with no warning errors at all
        warned_fail_ids = comp_prec["fail_id"].unique()
        silent = n_failures - len(warned_fail_ids)
        emit(f"\n  Failures with NO preceding errors (silent):  "
             f"{silent} / {n_failures}  ({silent/n_failures*100:.1f}%)\n")


# ── section 4: maintenance patterns ──────────────────────────────────────────

def section_maintenance_patterns(maint: pd.DataFrame) -> None:
    emit(f"\n{hr('=')}")
    emit("## 4. MAINTENANCE PATTERNS")
    emit(hr("="))

    counts = maint["comp"].value_counts().sort_index()
    emit(f"\n  Total component replacements: {len(maint):,}\n")
    emit(f"  {'Component':<12} {'Replacements':>14} {'% of total':>12}")
    emit(f"  {hr('─', 40)}")
    for comp, cnt in counts.sort_values(ascending=False).items():
        bar = "█" * (cnt // 50)
        emit(f"  {comp:<12} {cnt:>14,} {cnt/len(maint)*100:>11.1f}%  {bar}")

    # Time between replacements
    ms = maint.sort_values(["machineID", "comp", "datetime"])
    ms["gap_days"] = ms.groupby(["machineID", "comp"])["datetime"].diff().dt.days

    emit(f"\n  Average days between replacements (per machine/component pair):")
    emit(f"  {'Component':<12} {'Mean days':>10} {'Std':>8} {'Min':>6} {'Max':>6}")
    emit(f"  {hr('─', 46)}")
    for comp in COMPS:
        gaps = ms[ms["comp"] == comp]["gap_days"].dropna()
        if gaps.empty:
            continue
        emit(f"  {comp:<12} {gaps.mean():>10.1f} {gaps.std():>8.1f} "
             f"{gaps.min():>6.0f} {gaps.max():>6.0f}")


# ── section 5: machine age distribution ──────────────────────────────────────

def section_age_distribution(
    machines: pd.DataFrame, errors: pd.DataFrame
) -> None:
    emit(f"\n{hr('=')}")
    emit("## 5. MACHINE AGE DISTRIBUTION")
    emit(hr("="))

    ages = machines["age"]
    emit(f"\n  Age stats (years):")
    emit(f"    Mean:   {ages.mean():.1f}")
    emit(f"    Median: {ages.median():.1f}")
    emit(f"    Std:    {ages.std():.1f}")
    emit(f"    Min:    {ages.min()}    Max: {ages.max()}")

    machines = machines.copy()
    machines["age_bucket"] = pd.cut(
        machines["age"], bins=[0, 5, 10, 15, 20, 25],
        labels=["1-5", "6-10", "11-15", "16-20", "21-25"]
    )

    emit(f"\n  Distribution:")
    bucket_counts = machines["age_bucket"].value_counts().sort_index()
    for bucket, cnt in bucket_counts.items():
        bar = "█" * cnt
        emit(f"    {str(bucket):<8} {cnt:>3} machines  {bar}")

    # Error rate by age bucket
    error_counts = errors.groupby("machineID").size().rename("error_count")
    ae = machines.join(error_counts, on="machineID").fillna({"error_count": 0})
    ae["err_per_year"] = ae["error_count"] / ae["age"]

    emit(f"\n  Errors vs machine age:")
    emit(f"  {'Bucket':<10} {'Machines':>9} {'Avg total errors':>18} {'Avg errors/yr':>15}")
    emit(f"  {hr('─', 56)}")
    for bucket in bucket_counts.index:
        sub = ae[ae["age_bucket"] == bucket]
        emit(f"  {str(bucket):<10} {len(sub):>9} "
             f"{sub['error_count'].mean():>18.1f} {sub['err_per_year'].mean():>15.2f}")

    # Correlation coefficient
    corr = ae["age"].corr(ae["error_count"])
    emit(f"\n  Pearson correlation (age vs total errors): {corr:.3f}")
    if abs(corr) < 0.2:
        emit("  → Weak correlation — machine age is not a strong predictor of error volume.")
    elif corr > 0:
        emit("  → Positive correlation — older machines tend to log more errors.")
    else:
        emit("  → Negative correlation — younger machines tend to log more errors.")


# ── section 6: temporal patterns ─────────────────────────────────────────────

def section_temporal_patterns(errors: pd.DataFrame) -> None:
    emit(f"\n{hr('=')}")
    emit("## 6. TEMPORAL PATTERNS")
    emit(hr("="))

    # ── by hour ───────────────────────────────────────────────────────────────
    errors = errors.copy()
    errors["hour"] = errors["datetime"].dt.hour
    hourly = errors.groupby("hour").size()
    peak_h = int(hourly.idxmax())
    low_h  = int(hourly.idxmin())

    emit(f"\n  Errors by hour of day:")
    emit(f"  {'Hour':<6} {'Count':>7}  Histogram")
    emit(f"  {hr('─', 50)}")
    scale = hourly.max() / 30
    for h in range(24):
        cnt = hourly.get(h, 0)
        bar = "█" * int(cnt / scale)
        tag = " ← peak" if h == peak_h else (" ← low" if h == low_h else "")
        emit(f"  {h:02d}:00  {cnt:>7,}  {bar}{tag}")

    # ── by month of year (seasonality) ────────────────────────────────────────
    errors["month_of_year"] = errors["datetime"].dt.month
    moy = errors.groupby("month_of_year").size()
    peak_m = int(moy.idxmax())
    low_m  = int(moy.idxmin())

    emit(f"\n  Errors by month of year (seasonality — all years pooled):")
    emit(f"  {'Month':<6} {'Count':>7}  Histogram")
    emit(f"  {hr('─', 50)}")
    scale_m = moy.max() / 30
    for m in range(1, 13):
        cnt = moy.get(m, 0)
        bar = "█" * int(cnt / scale_m)
        tag = " ← peak" if m == peak_m else (" ← low" if m == low_m else "")
        emit(f"  {MONTH_NAMES[m]:<6} {cnt:>7,}  {bar}{tag}")

    # ── monthly totals (calendar) ─────────────────────────────────────────────
    errors["ym"] = errors["datetime"].dt.to_period("M")
    monthly = errors.groupby("ym").size()
    emit(f"\n  Monthly error totals (calendar):")
    emit(f"  {'Month':<10} {'Count':>7}")
    emit(f"  {hr('─', 20)}")
    for ym, cnt in monthly.items():
        emit(f"  {str(ym):<10} {cnt:>7,}")
    emit(f"\n  Range: min={monthly.min():,}  max={monthly.max():,}  "
         f"mean={monthly.mean():.0f}  std={monthly.std():.0f}")


# ── main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    emit("# MillBrain — Data Exploration Summary")
    emit(f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}")
    emit(f"Database:  {DB_PATH}\n")

    DOCS_DIR.mkdir(exist_ok=True)

    con = sqlite3.connect(DB_PATH)
    data = load_data(con)
    con.close()

    section_sensor_ranges(data["telemetry"])
    section_error_frequency(data["errors"])
    section_error_failure_correlation(data["errors"], data["failures"])
    section_maintenance_patterns(data["maint"])
    section_age_distribution(data["machines"], data["errors"])
    section_temporal_patterns(data["errors"])

    emit(f"\n{hr('=')}")
    emit("END OF EXPLORATION SUMMARY")
    emit(hr("="))

    MD_PATH.write_text("\n".join(_lines), encoding="utf-8")
    print(f"\nSaved to {MD_PATH}")


if __name__ == "__main__":
    main()
