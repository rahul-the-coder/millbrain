# Shift Handover Report
**MillBrain Standard Format | Paper Manufacturing Plant**

---

## Shift Information

| Field | Value |
|---|---|
| **Shift Period** | {Day 06:00–14:00 / Afternoon 14:00–22:00 / Night 22:00–06:00} |
| **Date** | {YYYY-MM-DD} |
| **Outgoing Supervisor** | |
| **Incoming Supervisor** | |
| **Handover Time** | {HH:MM} |
| **Production Target Met?** | YES / NO — Actual: {N} tonnes / Target: {N} tonnes |

---

## Machine Status Summary

### Machines Running — End of Shift

| Machine ID | Model | Section | Status | Notes |
|---|---|---|---|---|
| {machineID} | {model} | {section} | Running normal | |
| {machineID} | {model} | {section} | Running — monitor | {specific concern} |

### Machines Down — End of Shift

| Machine ID | Model | Section | Down Since | Reason | Est. Return |
|---|---|---|---|---|---|
| {machineID} | {model} | {section} | {HH:MM} | {WO# or description} | {HH:MM or unknown} |

**Total machines running:** {N} / 100
**Total machines down:** {N}

---

## Errors and Alarms During Shift

| Time | Machine ID | Error Code | Action Taken | Resolved? |
|---|---|---|---|---|
| {HH:MM} | {ID} | {error1–5} | {description} | YES / NO |

**MillBrain assessments issued this shift:** {N}
**Work orders generated this shift:** {N}
**High-confidence alerts (≥ 80%) issued:** {N}

**Any alarms that self-resolved without action:** *(list — these may indicate
sensor/transmitter issues or process transients)*

---

## Maintenance Completed This Shift

| Work Order # | Machine ID | Component | Work Done | Technician | Duration |
|---|---|---|---|---|---|
| WO-{} | {ID} | {comp1–4} | {description} | | {N} hrs |

**Planned PM completed:** {N} / {N} scheduled
**Emergency/reactive maintenance completed:** {N}

---

## Open Work Orders — Carried Over to Incoming Shift

| Work Order # | Machine ID | Priority | Component | Age of WO | Notes for Incoming |
|---|---|---|---|---|---|
| WO-{} | {ID} | {CRITICAL/HIGH/MEDIUM/LOW} | {comp} | {N} hrs open | {what incoming needs to know} |

**⚠ CRITICAL open items requiring immediate attention from incoming shift:**
```
{List any CRITICAL priority items that must be actioned within first hour
 of incoming shift. Be specific about machine, location, and urgency.}
```

---

## Upcoming Planned Maintenance — Next 24 Hours

| Machine ID | Component | Scheduled Date | Interval Due | Notes |
|---|---|---|---|---|
| {ID} | {comp} | {YYYY-MM-DD} | {N} days (avg: {N} days) | |

*MillBrain flags machines where days_since_replacement > 0.85 × avg_cycle
as "approaching interval" — review these with incoming supervisor.*

---

## Safety Incidents

**Injuries / First Aid:** {None / Description}
**Near Misses:** {None / Description}
**LOTO applied during shift:** {N} times — all removed at shift end: YES / NO
**Any LOTO remaining active at handover:**

| Machine ID | LOTO Applied By | Time Applied | Work Order # | Status |
|---|---|---|---|---|
| {ID} | {Name} | {HH:MM} | WO-{} | In progress — DO NOT RE-ENERGIZE |

**Environmental incidents:** {None / Description}
**Spills or releases:** {None / Description}

---

## Process / Quality Notes

**Grade being run:** {product grade}
**Any process deviations affecting quality:** {None / Description}
**Consistency, basis weight, moisture targets:** {Met / Off-target — describe}
**Broke accumulation:** {Normal / High — describe cause}

---

## Utilities / Infrastructure

**Steam pressure:** {Normal / {N} PSI — deviation noted}
**Compressed air:** {Normal / low at {section}}
**White water system:** {Normal / issue description}
**Chemical supply (retention, biocide, sizing):** {Normal / low on {chemical}}

---

## Notes for Incoming Shift

```
{Free-text field for the outgoing supervisor to communicate anything not
 captured above: unusual process conditions, personnel issues, expected
 deliveries, scheduled contractor work, management visits, etc.}

 Be specific. The incoming supervisor should be able to read this section
 and have a complete picture of the plant state without asking questions.
```

---

## Incoming Supervisor Acknowledgement

By signing below, the incoming supervisor confirms they have reviewed this
report, asked any questions of the outgoing supervisor, and accept
responsibility for the plant.

**Incoming Supervisor Signature:** _______________ **Time:** _______________

---

*Shift report archived in Maximo and available to MillBrain for historical
context queries. Reports older than 90 days are moved to cold storage.*
