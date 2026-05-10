# MillBrain — Project Overview

## Problem Statement

Manufacturing plants run dozens of machines continuously. When a machine throws
an error code, the operator on the floor has to answer three questions fast:

1. Is this a real problem or a nuisance alarm?
2. Which component is at risk?
3. What should I do right now?

Today that means flipping through paper binders, calling a senior technician,
or just resetting the alarm and hoping. Each wrong call costs hours of unplanned
downtime — or worse, a catastrophic failure that takes a machine offline for days.

**MillBrain** is an autonomous manufacturing operations agent that answers those
three questions in seconds. It combines a structured database of machine history,
a RAG layer over troubleshooting guides, and an LLM that reasons over grounded
context to produce a confidence-scored recommendation and a draft work order —
ready for the operator to review and approve.

The agent does **not** do predictive maintenance or ML. It responds intelligently
to errors *as they happen*, using the same information a seasoned technician would
use — maintenance records, recent sensor readings, error history, and institutional
knowledge encoded in troubleshooting guides.

---

## Dataset

Microsoft Azure Predictive Maintenance dataset. Five CSV files covering 100
machines across 2015.

| File | Rows | Description |
|---|---|---|
| PdM_telemetry.csv | 876,100 | Hourly volt, rotate, pressure, vibration per machine |
| PdM_errors.csv | 3,919 | Non-breaking error codes (error1–error5) |
| PdM_maint.csv | 3,286 | Component replacement records (comp1–comp4) |
| PdM_failures.csv | 761 | Actual failures that caused shutdowns |
| PdM_machines.csv | 100 | Machine model and age |

---

## Architecture

```
Incoming alarm  (machineID + errorID)
        │
        ▼
┌───────────────────┐
│  context_builder  │  ← queries SQLite for machine profile, recent errors,
│                   │    sensor readings, maintenance history, failure history
└────────┬──────────┘
         │  MachineContext
         ▼
┌───────────────────┐
│  confidence.py    │  ← scores all 4 components using error-failure correlations,
│                   │    maintenance status, sensor anomalies, alarm recency
└────────┬──────────┘
         │  ComponentRisk list (sorted by confidence)
         ▼
┌───────────────────┐
│   RAG retrieval   │  ← fetches relevant passages from troubleshooting guides
│   (coming next)   │    based on errorID + top-risk component
└────────┬──────────┘
         │  context + retrieved docs
         ▼
┌───────────────────┐
│   Claude (LLM)    │  ← reasons over the full briefing package,
│                   │    produces recommendation + draft work order
└───────────────────┘
```

---

## Project Structure

```
millbrain/
├── data/
│   ├── PdM_telemetry.csv           (876,100 rows)
│   ├── PdM_errors.csv              (3,919 rows)
│   ├── PdM_maint.csv               (3,286 rows)
│   ├── PdM_failures.csv            (761 rows)
│   ├── PdM_machines.csv            (100 rows)
│   └── millbrain.db                (SQLite — all tables loaded)
├── docs/
│   ├── project_overview.md             ← this file
│   ├── data_exploration_summary.md     ← raw analysis output
│   ├── error1_voltage_anomaly.md       ← RAG: troubleshooting guide
│   ├── error2_rotation_fault.md        ← RAG: troubleshooting guide
│   ├── error3_pressure_deviation.md    ← RAG: troubleshooting guide
│   ├── error4_vibration_excess.md      ← RAG: troubleshooting guide
│   ├── error5_composite_anomaly.md     ← RAG: troubleshooting guide
│   ├── equipment_spec_model1.md        ← RAG: equipment spec sheet
│   ├── equipment_spec_model2.md        ← RAG: equipment spec sheet
│   ├── equipment_spec_model3.md        ← RAG: equipment spec sheet
│   ├── equipment_spec_model4.md        ← RAG: equipment spec sheet
│   ├── lockout_tagout_procedure.md     ← RAG: mandatory safety reference
│   ├── work_order_template.md          ← RAG: CMMS work order format
│   ├── past_incidents.md               ← RAG: 15 real incidents from DB
│   └── shift_report_template.md        ← RAG: shift handover format
├── scripts/
│   ├── load_data.py            ← DB loader (incremental + audit trail)
│   ├── explore_data.py         ← data analysis → data_exploration_summary.md
│   ├── confidence.py           ← scoring module (importable)
│   └── context_builder.py      ← briefing package assembler
└── venv_millbrain/             ← Python virtual environment
```

---

## What's Built

### `scripts/load_data.py`

Loads all 5 CSVs into a SQLite database at `data/millbrain.db`.

**Key features:**
- **Incremental loading** — uses `INSERT OR IGNORE` via a temp-table pattern.
  Re-running the script with the same data inserts 0 rows. New rows appended
  to a CSV are picked up automatically. Use `--fresh` to force a full reload.
- **Audit trail** — every load run writes a record to the `load_audit` table:
  timestamp, source file, SHA-256 hash of the CSV, rows in CSV, rows inserted,
  rows skipped. The file hash tells you at a glance whether the source data
  changed between runs.
- **Data quality checks** — explicit per-table output for null values,
  duplicate detection, and machineID referential integrity.
- **Schema with UNIQUE constraints** — natural keys (e.g. `(datetime, machineID)`
  for telemetry) are enforced at the DB level, not just in script logic.
- **Indexes** on `(machineID, datetime)` for telemetry and errors tables so
  per-machine time-range queries are fast.

**Why SQLite:** Zero setup, single portable file, standard SQL, Python stdlib.
For a real plant system you'd migrate to PostgreSQL for concurrent writes and
native datetime types — the SQL we write is mostly standard so that migration
would not be dramatic.

---

### `scripts/explore_data.py`

Analyzes the database and writes `docs/data_exploration_summary.md`.
Produces the knowledge used to write RAG documents and hardcode the
correlation tables in `confidence.py`.

**Sections:**
1. Sensor ranges per model (mean, std, min, p5, p95, max)
2. Error frequency and average errors per machine per month
3. Error-to-failure correlation in the 24h pre-failure window
4. Maintenance patterns — replacement counts and average days between replacements
5. Machine age distribution and age vs error volume correlation
6. Temporal patterns — errors by hour of day and month of year

**Key finding used downstream:**

| Failure | Primary warning error | Reliability |
|---|---|---|
| comp1 | error1 | 95.8% of comp1 failures were preceded by error1 |
| comp2 | error2 AND error3 | 98.8% — both appear together |
| comp3 | error4 | 97.7% |
| comp4 | error5 | 98.3% |

These correlations are the foundation of the confidence scoring module.

---

### `scripts/confidence.py`

Standalone, importable module that scores the failure risk for all 4 components
given the current alarm context. Returns a sorted list of `ComponentRisk` objects.

#### Why confidence scoring?

In this dataset the error-failure correlations look clean (95–99%). In a real
plant they are not. More importantly, even here: error1 fires **1,010 times**
in 2015 but comp1 only fails **192 times**. That means 81% of error1 events
lead to nothing. Without confidence scoring, the agent would recommend
"inspect comp1" 1,010 times a year and operators would stop reading it within
a week. Confidence scoring is what separates a useful agent from a noisy one.

#### The formula

For each component:

```
base_signal        = max error→failure correlation among all errors active in last 24h
                     (hardcoded from data exploration)

maintenance_factor = multiplier based on days since last replacement vs avg cycle:
                       > 1.5× overdue  →  1.35×  (well past due, higher risk)
                       > 1.0× overdue  →  1.15×
                       < 0.25× cycle   →  0.30×  (just replaced, very unlikely)
                       < 0.50× cycle   →  0.65×
                       otherwise       →  1.00×  (neutral)

sensor_bonus       = +0.04 per sensor reading outside the p5–p95 normal range
                     for this machine model, capped at +0.12

recency_bonus      = +0.05 if trigger error fired 3+ times in last 6h
                     +0.02 if fired 2 times
                      0.00 otherwise

confidence         = min(base_signal × maintenance_factor + sensor_bonus + recency_bonus, 0.99)
```

#### What the formula does in practice

| Scenario | Result |
|---|---|
| error1 fires, comp1 overdue 43 days | 99% HIGH — raise work order now |
| error1 fires, comp1 replaced 8 days ago | 29% LOW — likely nuisance alarm, monitor |
| error2 + error3 both active, comp2 overdue 13 days, alarm repeated | 99% HIGH |
| error3 only, all sensors anomalous, comp4 very overdue | 30% LOW — ambiguous, watch comp4 |

The `level` property maps confidence to HIGH / MEDIUM / LOW / NEGLIGIBLE so the
LLM and operator always see a plain-English signal alongside the number.

#### Why each factor matters

**Base signal** is derived from real historical data — it's not guesswork.
When error1 appears, the dataset tells us comp1 was involved 95.8% of the time.

**Maintenance factor** prevents false positives after a service. Without it, a
component replaced this morning would still score 95% because the error fired.
That would immediately destroy operator trust. The 0.30× suppression for
components replaced within 25% of their average cycle makes the agent
behave like an experienced technician who says "we just changed that part —
this alarm is probably not about comp1."

**Sensor bonus** catches degradation that errors alone miss. A machine running
at borderline voltage and above-normal vibration is in a worse state than a
machine with the same error code but normal sensors.

**Recency bonus** rewards persistence. A one-off alarm is less worrying than
the same alarm firing three times in six hours. This is a lightweight proxy
for "the situation is getting worse, not stable."

---

### `scripts/context_builder.py`

Given a `machineID` and `errorID`, runs 6 targeted DB queries and assembles
a `MachineContext` dataclass containing everything the LLM needs to reason well.

#### Why a context builder?

Without it, the LLM prompt would be: *"Machine 42 has error1. What should
we do?"* The LLM would give a generic answer because it has no grounded facts.

With it, the prompt contains:
- This specific machine's model, age, and full maintenance history
- Every error it threw in the last 24h and 7 days
- How many times the trigger alarm fired in the last 6 hours
- Its last 3 sensor readings averaged, compared against the normal p5–p95
  envelope for its model type
- Days since last replacement for each component vs the average cycle
- Its last 5 failures (institutional memory for this specific machine)
- The scored `ComponentRisk` table — confidence, level, and a one-line explanation

The LLM is then reasoning over *specific, grounded facts* rather than general
manufacturing knowledge. That's what makes the output actionable.

#### Important implementation detail — the `as_of` bug

All DB queries that touch time-sensitive data (maintenance history, failures,
errors) are filtered by `datetime <= as_of`. Without this, a query run at
2015-12-30 would see the 2015-12-31 comp1 replacement that happened *after*
the failure, making the system think the component was just serviced and
suppressing confidence from 99% to 29%. In a real plant that would be a
missed critical alarm. Always filter history to the point-in-time you are
reasoning from.

#### `format_for_prompt()` output structure

```
MACHINE CONTEXT REPORT
  Machine profile (ID, model, age)
  Trigger alarm and as-of timestamp
  Recent error activity (24h, 7d, 6h recency count)
  Sensor readings vs normal range
  Maintenance status per component (last replaced, days ago, overdue status)
  Component risk table (confidence %, level, explanation)
  Failure history (last 5 events on this machine)
  Summary assessment line
```

---

## Key Data Insights

### Normal sensor ranges (all models nearly identical)

| Sensor | p5 | p95 | Unit |
|---|---|---|---|
| volt | ~145.5 | ~196.6 | V |
| rotate | ~358 | ~531 | RPM |
| pressure | ~84 | ~121 | PSI |
| vibration | ~32 | ~49 | — |

Model differences are negligible — one shared baseline works for all 4 models.

### Error frequency

| Error | Count | % of total |
|---|---|---|
| error1 | 1,010 | 25.8% |
| error2 | 988 | 25.2% |
| error3 | 838 | 21.4% |
| error4 | 727 | 18.6% |
| error5 | 356 | 9.1% |

Average 3.40 errors per machine per month across all types.

### Average component replacement cycle

| Component | Avg days | Std |
|---|---|---|
| comp1 | 61.1 | 59.6 |
| comp2 | 57.2 | 59.3 |
| comp3 | 62.0 | 59.8 |
| comp4 | 61.6 | 60.6 |

All four components have nearly identical average cycles (~60 days). The high
standard deviation reflects machines that go well beyond the average before
replacement — exactly the overdue cases where failure risk is elevated.

### Machine age vs errors

Pearson correlation between age and total errors: **0.107** (weak).
Machine age is not a meaningful predictor of error volume in this dataset.
The agent does not use age as a risk factor.

### Notable data artefacts

- **6am error spike** — 1,122 errors at hour 06 vs ~110–140 any other hour.
  This is when the dataset records errors — likely a batch timestamp, not a real
  operational pattern. Do not use hourly patterns as a risk signal.
- **2016-01 data is incomplete** — only 2 error records. Treat 2016 as a
  dataset boundary, not a trend.

---

## RAG Document Library

13 documents, ~14,400 words total. All sensor ranges and correlation percentages
are derived from actual data exploration — no values were invented.

### Troubleshooting guides (5)

| Document | Error | Primary failure | Key thresholds |
|---|---|---|---|
| error1_voltage_anomaly.md | Voltage anomaly | comp1 (95.8%) | Normal: 145.5–196.6 V |
| error2_rotation_fault.md | Rotation fault | comp2 (98.8%) | Normal: 358–531 RPM |
| error3_pressure_deviation.md | Pressure deviation | comp2 (98.8%) | Normal: 83.6–120.9 PSI |
| error4_vibration_excess.md | Vibration excess | comp3 (97.7%) | Normal: 31.8–49.6 VIU · ISO 10816 ref |
| error5_composite_anomaly.md | Composite anomaly | comp4 (98.3%) | Multi-sensor correlation logic |

### Equipment specification sheets (4)

One per model. Each contains: sensor p5–p95 ranges from data, avg component
replacement intervals, model-specific known issues, maintenance schedule,
safety notes.

### Operational documents (4)

| Document | Purpose |
|---|---|
| lockout_tagout_procedure.md | OSHA 29 CFR 1910.147 + Ontario OHSA 8-step LOTO. Referenced in every work order. |
| work_order_template.md | Full CMMS format with MillBrain confidence score fields and LOTO checklist |
| past_incidents.md | 15 incidents from real machineIDs/dates in the DB — root cause, resolution, lessons |
| shift_report_template.md | Shift handover format with MillBrain alarm summary fields |

---

## Python Environment

```bash
# Activate
source venv_millbrain/bin/activate

# Load / update database
python scripts/load_data.py              # incremental (default)
python scripts/load_data.py --fresh      # drop and reload

# Analyse data
python scripts/explore_data.py           # regenerates data_exploration_summary.md

# Demo confidence scoring (4 scenarios)
python scripts/confidence.py

# Demo context builder
python scripts/context_builder.py 64 error1 "2015-12-30 06:00:00"
```

---

## What's Next

| Step | Description |
|---|---|
| RAG layer | Chunk and embed all `docs/` files into a vector store. Retrieve top-k passages relevant to the active error + top-risk component. |
| Agent loop | Wire context_builder + RAG retrieval into a Claude API call. Claude reasons over the full briefing and produces a recommendation. |
| Work order drafting | Structured output (tool use) to auto-draft a work order with machineID, component, priority, and recommended action. |
| Multi-alarm triage | Priority queue across simultaneous alarms — rank by confidence so operators know what to address first. |
