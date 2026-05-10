# Error5 — Composite / Multi-Sensor Anomaly
**MillBrain Troubleshooting Guide | Paper Manufacturing Plant**

---

## What This Error Means

Error5 is triggered when multiple sensor readings deviate from normal
operating ranges simultaneously, indicating a correlated system-level
disturbance rather than a single-point fault. In a paper mill context, this
typically manifests as a concurrent shift in pressure, rotation, and vibration
— the signature of a failing mechanical seal assembly (comp4) that is allowing
process fluid to enter the bearing/drive area.

Error5 is the least frequent error in the fleet (356 occurrences in 2015,
9.1% of all logged errors), but it carries the **highest single-error
predictive value** for one specific failure type.

**Correlation with component failure:**
- **comp4 failure: 98.3%** — error5 preceded comp4 failure in 98.3% of all
  comp4 events. This is the strongest single-error to single-component
  correlation in the entire fleet.
- comp2 failure: 5.4% secondary signal
- comp3 failure: 4.6% secondary signal

> When error5 fires, the question is not whether comp4 will fail —
> it is how many hours remain before it does.

---

## Understanding Correlated Sensor Deviation

Unlike errors 1–4, which each correspond to a single sensor crossing a
threshold, error5 is a composite signal. It fires when the monitoring system
detects that **at least two sensors** are simultaneously outside their normal
envelopes (p5–p95) and the deviations are directionally consistent with a
known failure mode.

### Typical correlated patterns for comp4 failure:

| Pattern | What it indicates |
|---|---|
| Pressure ↓ + Vibration ↑ | Seal leak reducing system pressure; seal face contact generating vibration |
| Rotation ↓ + Pressure ↓ | Seal-induced drag on shaft reducing speed while pressure drops |
| Vibration ↑ + Pressure ↑ | Blocked seal flush causing cavity pressure buildup and vibration |
| All three sensors deviate | Advanced seal failure — stop machine within 1 shift |

### Why single-sensor thresholds miss this

A degrading comp4 seal often produces deviations in each sensor that are
individually below the error1–error4 thresholds. Each sensor alone looks like
noise. It is the simultaneous, directionally correlated deviation across
multiple sensors that reveals the system-level fault. This is why error5 exists
as a distinct alarm class.

---

## Normal Operating Ranges (For Reference)

All sensor normals apply. A composite anomaly is defined as **two or more**
of the following being true simultaneously:

| Sensor | Normal range (p5–p95, all models) | Anomaly threshold |
|---|---|---|
| Voltage | 145.5 — 196.6 V | Below 145.5 or above 196.6 V |
| Rotation | 358 — 531 RPM | Below 358 or above 531 RPM |
| Pressure | 83.6 — 120.9 PSI | Below 83.6 or above 120.9 PSI |
| Vibration | 31.8 — 49.6 VIU | Above 49.3 VIU |

---

## Symptoms to Watch For

- Two or more PI trends departing from normal at the same time
- Seal gland area wet or warm to touch (process fluid ingestion)
- White/milky fluid at drain under machine (process fluid mixing with lube)
- Speed slightly reduced without any load change
- Pressure slightly reduced without any valve or pump change
- Vibration slightly elevated without any imbalance source

Each symptom individually may appear minor. Together they confirm seal failure.

---

## Common Root Causes

### 1. Mechanical Seal Face Wear (Primary Cause)
After an average of 61.6 days of operation (comp4 avg replacement cycle), the
seal faces wear to a point where bypass flow begins. This simultaneously:
- Reduces system pressure (fluid bypass)
- Introduces fluid to the bearing, increasing drag and reducing speed
- Creates face contact vibration as the seal rings skip

### 2. Seal Flush System Failure
Loss of clean seal flush water causes the seal faces to run dry or with
contaminated fluid. This accelerates face wear and can cause thermal distortion
of the seal ring, producing all three sensor deviations rapidly.

### 3. Shaft Deflection or Runout
Excessive shaft radial runout (> 0.05 mm at the seal) causes the seal faces to
open and close cyclically, producing periodic leakage, pressure pulses, and
vibration at shaft frequency.

### 4. Incorrect Seal Installation
After a comp4 replacement, incorrect spring setting or face surface finish
causes premature failure within days. If error5 fires within 2 weeks of a
comp4 replacement, suspect installation quality before assuming normal wear.

### 5. Process Upsets Driving Cavitation
Sudden changes in process conditions (pulp consistency spike, flow surge)
can cause transient cavitation that simultaneously affects pressure, rotation,
and vibration. This typically self-resolves within minutes — if error5 persists
for > 30 minutes, it is not a process transient.

---

## Step-by-Step Diagnostic Procedure

**BEFORE ANY WORK — Complete LOTO per `lockout_tagout_procedure.md`**
**Pressurized seal systems retain energy after electrical isolation —
verify seal flush pressure is relieved before opening any seal gland.**

1. **Identify which sensors are deviating.** Pull current readings for all
   four sensors. Record exact values and direction (high/low) for each.

2. **Determine if the pattern matches comp4 (seal failure):**
   - Pressure low + vibration high → Yes, likely seal face wear
   - Rotation low + pressure low → Yes, likely seal drag
   - All three deviating → Yes, advanced failure — proceed to step 6

3. **Assess the time pattern.** Pull PI historian for the past 6 hours.
   - Gradual drift over hours → steady seal degradation (plan stop within shift)
   - Sudden onset within 30 minutes → process transient or catastrophic seal
     event (stop machine now)

4. **Walk to machine. Inspect seal gland area.** Presence of process fluid,
   steam, or unusual warmth confirms active seal leakage.

5. **Check comp4 last replacement date.** If > 61 days, failure is consistent
   with normal wear-cycle failure.

6. **If any of the following:** stop machine immediately.
   - All four sensors outside normal simultaneously
   - Visible fluid leak from seal gland
   - Vibration > 55 VIU alongside pressure < 80 PSI
   - Seal area temperature > 60°C

7. **Issue comp4 replacement work order.** Note all deviating sensors and
   their values at time of alarm.

---

## Interpreting the MillBrain Composite Assessment

When MillBrain reports error5, the context report will show:
- Which specific sensors are outside normal range
- The directional pattern (low/high)
- Comp4 confidence score adjusted for maintenance history
- Recommended action level (HIGH / MEDIUM / LOW)

The agent will note when the pattern matches the known comp4 failure signature
and when it does not (e.g., a process transient that self-resolved).

---

## Recommended Immediate Actions

| Confidence | Action |
|---|---|
| HIGH ≥ 80% — pattern matches comp4 signature | Stop machine at next safe break point. Issue comp4 (mechanical seal) replacement work order. |
| MEDIUM 50–79% — partial deviation | Walk machine. Inspect seal gland. Recheck in 15 minutes. |
| LOW < 50% — single brief excursion | Monitor. If self-resolves within 30 minutes, log as process transient. If persists, re-evaluate. |

---

## When to Escalate

Escalate to Mechanical Maintenance Lead immediately if:
- All four sensors deviate simultaneously
- Visible process fluid leak from sealed area
- Machine is part of a critical path process line with no backup
- Error5 fires within 14 days of a comp4 replacement (installation quality issue)
- Vibration exceeds 60 VIU at any point during the event

---

## References
- `lockout_tagout_procedure.md` — mandatory; note pressurized seal systems
- `error3_pressure_deviation.md` — pressure component of composite
- `error4_vibration_excess.md` — vibration component of composite
- `equipment_spec_model1.md` through `equipment_spec_model4.md`
- `work_order_template.md`
