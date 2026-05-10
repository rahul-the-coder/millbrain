# MillBrain — Claude Context

## What This Project Is

MillBrain is an autonomous manufacturing operations agent (AI Engineering bootcamp
capstone). It responds to equipment alarms on 100 industrial machines by querying
a SQLite database of machine history, scoring failure risk with a confidence
formula, retrieving relevant troubleshooting guides via RAG, and producing a
recommendation + draft work order via Claude.

**Not predictive maintenance. Not ML. Reactive + RAG + LLM reasoning.**

---

## Python Environment

```bash
source venv_millbrain/bin/activate          # always activate first
python scripts/<script>.py                  # run any script
```

No `python` alias — use `python3` or the venv binary directly.

---

## Key Files

| File | Purpose |
|---|---|
| `data/millbrain.db` | SQLite database — single source of truth |
| `scripts/load_data.py` | Loads CSVs → DB. Incremental by default. `--fresh` to reset. |
| `scripts/explore_data.py` | Data analysis → `docs/data_exploration_summary.md` |
| `scripts/confidence.py` | Scores component failure risk. Importable module. |
| `scripts/context_builder.py` | Assembles LLM briefing package from DB. Imports confidence.py. |
| `docs/project_overview.md` | Full human-readable project documentation |
| `docs/data_exploration_summary.md` | Raw exploration output — actual numbers from dataset |

---

## Database Schema

```
machines    (machineID PK, model, age)
telemetry   (id, datetime, machineID, volt, rotate, pressure, vibration)
            UNIQUE(datetime, machineID)
errors      (id, datetime, machineID, errorID)
            UNIQUE(datetime, machineID, errorID)
maintenance (id, datetime, machineID, comp)
            UNIQUE(datetime, machineID, comp)
failures    (id, datetime, machineID, failure)
            UNIQUE(datetime, machineID, failure)
load_audit  (id, loaded_at, table_name, source_file, file_hash,
             rows_in_csv, rows_inserted, rows_skipped)
```

All datetimes stored as ISO-8601 TEXT strings (sort correctly in SQLite).
Foreign keys enabled. Indexes on (machineID, datetime) for telemetry + errors.

---

## Confidence Scoring (confidence.py)

### Formula

```
confidence = min(base_signal × maintenance_factor + sensor_bonus + recency_bonus, 0.99)
```

| Factor | Logic |
|---|---|
| `base_signal` | max(error→failure correlation) across all errors active in last 24h |
| `maintenance_factor` | >1.5× overdue → 1.35× · >1.0× → 1.15× · <0.25× cycle → 0.30× · <0.50× → 0.65× · else 1.0× |
| `sensor_bonus` | +0.04 per sensor outside p5–p95, capped at +0.12 |
| `recency_bonus` | +0.05 if trigger fired 3+ times in 6h · +0.02 if 2 times |

### Error → Failure Correlations (hardcoded from data exploration)

```
error1 → comp1  95.8%      error4 → comp3  97.7%
error2 → comp2  98.8%      error5 → comp4  98.3%
error3 → comp2  98.8%      (error2 + error3 together = classic comp2 signature)
```

### Average Replacement Cycles

```
comp1 = 61.1 days    comp2 = 57.2 days    comp3 = 62.0 days    comp4 = 61.6 days
```

### Confidence Levels

```
HIGH ≥ 80%    MEDIUM 50–79%    LOW 20–49%    NEGLIGIBLE < 20%
```

### Key Scenarios

| Scenario | Result |
|---|---|
| error1, comp1 overdue 43d, volt anomalous | 99% HIGH |
| error1, comp1 replaced 8 days ago | 29% LOW — maintenance suppression working |
| error2 + error3 both active, comp2 overdue 13d | 99% HIGH |
| error3 only, 4 sensors anomalous, comp4 very overdue | 30% LOW — ambiguous |

---

## Sensor Normal Ranges (p5–p95 from data, all models nearly identical)

| Sensor | p5 | p95 | Unit |
|---|---|---|---|
| volt | ~145.5 | ~196.6 | V |
| rotate | ~358 | ~531 | RPM |
| pressure | ~84 | ~121 | PSI |
| vibration | ~32 | ~49 | VIU |

Model-level differences are negligible. Per-model exact values in
`docs/data_exploration_summary.md` Section 1 and hardcoded in `confidence.py`
as `SENSOR_NORMALS`.

---

## Context Builder (context_builder.py)

`build_context(machine_id, trigger_error, as_of=None)` → `MachineContext`

Runs 6 DB queries, calls `score_components()`, returns structured dataclass.
`ctx.format_for_prompt()` renders everything as LLM-ready text.

### Critical — the `as_of` filter

**All time-sensitive queries must include `datetime <= as_of`.**
Without it, post-failure maintenance records bleed into the context and collapse
confidence from 99% to 29%. This bug was caught and fixed — never remove the
filter.

### Verified on real data

Machine 64, error1, as_of 2015-12-30:
→ comp1 104 days since replacement (overdue 43d) → **99% HIGH**
→ comp1 actually failed 2015-12-31 ✓

---

## RAG Document Library (docs/)

13 documents, ~14,400 words. All sensor thresholds and percentages are real
numbers from the dataset — nothing invented.

```
error1_voltage_anomaly.md       → comp1  VFD/motor  voltage 145.5–196.6V
error2_rotation_fault.md        → comp2  bearings   rotation 358–531 RPM
error3_pressure_deviation.md    → comp2  seals/pump pressure 83.6–120.9 PSI
error4_vibration_excess.md      → comp3  refiners   vibration 31.8–49.6 VIU  ISO 10816
error5_composite_anomaly.md     → comp4  mech seal  multi-sensor pattern
equipment_spec_model1.md        → sensor ranges, cycles, known issues
equipment_spec_model2.md        → dryer section specifics, steam environment
equipment_spec_model3.md        → refiner specifics, highest vibration class
equipment_spec_model4.md        → auxiliary/utility drives, high-cycle issues
lockout_tagout_procedure.md     → OSHA 29 CFR 1910.147 + Ontario OHSA 8-step LOTO
work_order_template.md          → CMMS format with MillBrain confidence fields
past_incidents.md               → 15 real incidents (machineIDs + dates from DB)
shift_report_template.md        → shift handover format
```

**Company name in all docs:** "Paper Manufacturing Plant" (anonymised for public repo)

---

## Design Decisions — Don't Undo These

| Decision | Why |
|---|---|
| `INSERT OR IGNORE` via temp table for incremental loads | Deduplication at DB level via UNIQUE constraints, not script logic |
| Datetimes as ISO-8601 TEXT in SQLite | Sorts correctly with text ops; no native datetime type in SQLite |
| `as_of` filter on all history queries | Prevents future records bleeding into context (see context builder bug above) |
| `confidence` capped at 0.99 not 1.0 | Never express certainty; always leaves room for "silent failures" (4.2% of comp1 failures had no preceding errors) |
| No ML / predictive models | Explainability — operators and VPs trust rule+RAG+LLM over black-box scores |
| Company name anonymised | Public GitHub repo — no real company names in docs |

---

## Data Artefacts — Don't Use as Signals

- **6am error spike** — 1,122 errors at 06:00 vs ~110–140 at other hours.
  Batch timestamp artefact. Not a real operational pattern.
- **2016-01 has only 2 records** — dataset ends early Jan 2016. Incomplete month.

---

## Current State

- [x] SQLite DB loaded with all 5 tables + audit trail + incremental loading
- [x] Data exploration complete → `data_exploration_summary.md`
- [x] Confidence scoring module (`confidence.py`)
- [x] Context builder (`context_builder.py`)
- [x] RAG document library (13 docs in `docs/`)
- [ ] RAG layer — chunk + embed docs into vector store
- [ ] Agent loop — context_builder + RAG + Claude API call
- [ ] Work order drafting — structured output via tool use
- [ ] Multi-alarm triage — priority queue across simultaneous alarms

---

## Next Step

Build the RAG layer:
1. Chunk all `docs/` markdown files
2. Embed with an embedding model
3. Store in a vector DB (ChromaDB or similar — no external service needed)
4. `retrieve(error_id, component) → top-k passages`
5. Plug retrieved passages into `format_for_prompt()` output before LLM call
