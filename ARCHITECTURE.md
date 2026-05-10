# MillBrain — System Architecture

## Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    Operator / Supervisor                     │
│                  (browser via Fly.io URL)                   │
└─────────────────────────┬───────────────────────────────────┘
                          │ HTTPS
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                  OpenClaw Gateway                           │
│              (Node.js, port 3000, Fly.io)                   │
│                                                             │
│  • WebSocket control UI (webchat)                           │
│  • Heartbeat scheduler (cron)                               │
│  • Session management                                       │
│  • Skill loader (reads SKILL.md files)                      │
└─────────────────────────┬───────────────────────────────────┘
                          │ Anthropic Messages API
                          ▼
┌─────────────────────────────────────────────────────────────┐
│            Claude Sonnet 4.6 (LLM)                         │
│         via DataExpert proxy → Anthropic                    │
│                                                             │
│  System prompt = SOUL.md + AGENTS.md + skill list           │
│  Tools = exec (bash), read, write, web_search, ...          │
└──────┬──────────────────┬──────────────────┬───────────────┘
       │                  │                  │
       ▼                  ▼                  ▼
┌────────────┐   ┌────────────────┐   ┌─────────────────────┐
│  SQLite DB │   │  Search API    │   │   Skill Scripts     │
│            │   │  (Flask :5555) │   │                     │
│ millbrain  │   │                │   │ check_sensors       │
│ .db        │   │  ChromaDB      │   │ lookup_maint        │
│            │   │  bge-small     │   │ monitor_errors      │
│ machines   │   │  en-v1.5       │   │ search_sop          │
│ telemetry  │   │                │   │ draft_work_order    │
│ errors     │   │  32 chunks     │   │ answer_question     │
│ maintenance│   │  from 13 SOPs  │   │ generate_shift_     │
│ failures   │   │                │   │   report            │
└────────────┘   └────────────────┘   │ ensure_search_api   │
                                      └─────────────────────┘
```

---

## Data Flow — Alarm Diagnosis

```
1. Operator reports alarm  →  "Machine 64 | error1"
         │
         ▼
2. Claude reads check_sensors SKILL.md
   → runs SQL: SELECT volt, rotate, pressure, vibration
               FROM telemetry WHERE machineID=64
               ORDER BY datetime DESC LIMIT 24h
   → compares against p5–p95 sensor normals
         │
         ▼
3. Claude reads lookup_maint SKILL.md
   → runs SQL: SELECT comp, MAX(datetime) as last_replaced
               FROM maintenance WHERE machineID=64
   → calculates days since replacement vs avg cycle
   → applies maintenance_factor to confidence score
         │
         ▼
4. Claude reads search_sop SKILL.md
   → HTTP GET localhost:5555/search?q=error1+voltage+anomaly
   → Flask API embeds query with bge-small-en-v1.5
   → ChromaDB returns top-3 matching SOP chunks
   → Claude receives passage + source document name
         │
         ▼
5. Claude computes confidence score:
   confidence = min(
     base_signal × maintenance_factor
     + sensor_bonus + recency_bonus,
     0.99
   )
         │
         ▼
6. Claude outputs structured report:
   • Machine ID + error code
   • Sensor table (NORMAL / HIGH / LOW)
   • Maintenance status (days since, overdue flag)
   • Confidence level (HIGH / MEDIUM / LOW / NEGLIGIBLE)
   • Recommended action + source document citation
   • Offer to draft work order
```

---

## Confidence Formula

```
confidence = min(base_signal × maintenance_factor + sensor_bonus + recency_bonus, 0.99)
```

| Factor | Value |
|---|---|
| `base_signal` | max(error→failure correlation) across active errors in last 24h |
| `maintenance_factor` | >1.5× overdue → 1.35× · >1.0× → 1.15× · <0.25× cycle → 0.30× |
| `sensor_bonus` | +0.04 per sensor outside p5–p95, capped at +0.12 |
| `recency_bonus` | +0.05 if error fired 3+ times in 6h · +0.02 if 2 times |

**Capped at 0.99** — the system never claims certainty.

---

## Deployment Architecture (Fly.io)

```
┌─────────────────────────────────────────┐
│  Fly.io Machine (shared-cpu-1x, 2GB)   │
│                                         │
│  /data/  (persistent 3GB volume)        │
│  ├── workspace/                         │
│  │   ├── millbrain.db   (220MB)         │
│  │   ├── chroma_db/     (1.5MB)         │
│  │   ├── search_api.py                  │
│  │   └── SOUL.md                        │
│  ├── venv/              (1.7GB)         │
│  │   └── sentence-transformers          │
│  │       chromadb, flask, torch-cpu     │
│  ├── plugin-skills/     (8 skills)      │
│  └── agents/main/agent/                 │
│      ├── SOUL.md                        │
│      ├── model.json                     │
│      └── auth-profiles.json             │
│                                         │
│  Processes:                             │
│  • OpenClaw gateway   (port 3000)       │
│  • Flask search API   (port 5555)       │
└─────────────────────────────────────────┘
```

---

## RAG Knowledge Base

| Document | Covers | Linked Component |
|---|---|---|
| `error1_voltage_anomaly.md` | VFD/motor voltage faults | comp1 |
| `error2_rotation_fault.md` | Bearing rotation faults | comp2 |
| `error3_pressure_deviation.md` | Seal/pump pressure faults | comp2 |
| `error4_vibration_excess.md` | Refiner vibration (ISO 10816) | comp3 |
| `error5_composite_anomaly.md` | Multi-sensor mechanical seal | comp4 |
| `equipment_spec_model1–4.md` | Sensor ranges, cycles, known issues | all |
| `lockout_tagout_procedure.md` | OSHA 29 CFR 1910.147 LOTO | safety |
| `work_order_template.md` | CMMS format with confidence fields | ops |
| `past_incidents.md` | 15 real incidents from DB | all |
| `shift_report_template.md` | Shift handover format | ops |
