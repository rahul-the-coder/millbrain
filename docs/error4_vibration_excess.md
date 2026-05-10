# Error4 — Vibration Excess
**MillBrain Troubleshooting Guide | Paper Manufacturing Plant**

---

## What This Error Means

Error4 is triggered when the vibration level on a machine exceeds the
monitored threshold. In a paper mill, vibration is monitored on refiner disc
assemblies, press roll bearings, dryer cylinder journals, pump casings, and
motor frames. Excessive vibration is the most mechanically destructive
condition in the fleet — it accelerates bearing fatigue, loosens fasteners,
cracks frames, and causes secondary damage to adjacent equipment.

Error4 accounts for 727 occurrences in 2015 (18.6% of all logged errors).

**Correlation with component failure:**
- **comp3 failure: 97.7%** — error4 preceded comp3 failure in 97.7% of all
  comp3 events. Comp3 represents the mechanical assembly (refiner plates,
  roll journal bearings, or gearbox) that generates or absorbs vibration.
- comp2 failure: 7.6% secondary signal
- comp4 failure: 5.0% secondary signal

> **This is the most critical single-sensor error in the fleet.** Unaddressed
> vibration failures can cause catastrophic mechanical damage within hours.
> A comp3 failure triggered by error4 without intervention has caused unplanned
> downtime of 8–24 hours in historical incidents.

---

## Normal Operating Range

Based on fleet telemetry across all 100 machines (2015 full-year data):

| Model | Mean (VIU) | Normal range p5–p95 (VIU) | Max recorded (VIU) |
|---|---|---|---|
| model1 | 40.4 | **31.9 — 49.6** | 70.6 |
| model2 | 40.4 | **31.9 — 49.4** | 71.8 |
| model3 | 40.4 | **31.9 — 49.4** | 76.8 |
| model4 | 40.3 | **31.8 — 49.3** | 72.0 |

> VIU = Vibration Index Units (normalized fleet metric).
> **Threshold for error4:** Reading above p95 (≥ 49.3–49.6 VIU depending on
> model) sustained for two consecutive scan cycles.

---

## ISO 10816 Vibration Severity Reference

ISO 10816 classifies vibration severity for rotating machinery into four zones:

| Zone | Description | Recommended Action |
|---|---|---|
| A | Newly commissioned — excellent | No action |
| B | Acceptable for long-term operation | Monitor |
| C | Alarm — investigate promptly | Schedule inspection |
| D | Danger — risk of damage | Stop machine |

Readings in the upper quartile of the normal range (VIU 45–49) correlate with
ISO Zone C for most equipment classes in this fleet. Readings above 49.5 VIU
correlate with Zone D and require immediate action.

---

## Symptoms to Watch For

- Vibration trending upward over multiple shifts (imbalance or alignment drift)
- Sudden spike in vibration (looseness, blade/plate fragment)
- Cyclic vibration (once per revolution) — classic imbalance or bent shaft
- High-frequency vibration superimposed on normal signal — bearing defect
- Visible machine movement at the frame or base plate
- Fasteners loosening (check after any vibration event)
- Audible change in machine tone — roughness, periodic impact

---

## Common Root Causes

### 1. Mechanical Imbalance (Most Common in Refiners)
Uneven wear of refiner plates, accumulated fiber/debris on rotating parts, or
a missing/broken balance weight. Produces once-per-revolution vibration that
builds gradually as wear progresses.

### 2. Shaft or Coupling Misalignment
Angular or parallel misalignment between motor and driven equipment produces
twice-per-revolution vibration. Often follows bearing replacement or coupling
maintenance if alignment is not verified with a dial indicator or laser tool.

### 3. Structural Looseness
Loose foundation bolts, cracked base plate welds, or worn anti-vibration
mounts allow the machine frame to amplify vibration. Check all hold-down
bolts for torque after any vibration event — vibration is self-perpetuating
once looseness develops.

### 4. Resonance
Operating speed may coincide with a natural frequency of the machine frame
or piping system. Resonance produces large amplitudes at specific speeds.
If vibration changes dramatically with small speed changes, resonance is
likely. Changing operating speed by 5–10% will confirm or rule this out.

### 5. Bearing Defect Frequencies
Degraded rolling element bearings produce characteristic defect frequencies
(BPFO, BPFI, FTF, BSF). These appear as sub-harmonic peaks in a vibration
spectrum. High-frequency vibration with normal overall levels can still
indicate early bearing damage — a spectrum analyzer is required for
definitive diagnosis.

### 6. Process-Side Causes
In refiners: plate gap too tight, fiber pad uneven, or woody impurities
causing impulse loading. In pumps: impeller erosion or cavitation (check
pressure simultaneously). In press rolls: felt loading uneven or roll
surface damaged.

---

## Step-by-Step Diagnostic Procedure

**BEFORE ANY MECHANICAL WORK — Complete LOTO per `lockout_tagout_procedure.md`**

1. **Check rate of increase.** A gradual rise over days = imbalance/alignment
   drift (plan maintenance). A sudden spike = structural event (stop machine).

2. **Compare to baseline.** Pull PI historian trend for the past 7 days.
   Is this a new level or a continuation of a rising trend?

3. **Walk the machine with a vibration pen or smartphone accelerometer.**
   Identify the highest-vibration location: bearing housing, frame, coupling
   guard, or base plate.

4. **Check for structural looseness.** Attempt to rock the motor by hand
   (machine OFF, LOTO applied). Check base plate bolts for hand-tightness.
   Visually inspect welds at machine feet.

5. **If machine is still running:** Observe whether vibration varies with
   load or speed. Load-dependent vibration suggests process-side cause.
   Speed-dependent vibration suggests resonance or imbalance.

6. **Check bearing temperatures.** Bearing surface temp > 80°C alongside
   elevated vibration indicates bearing defect, not imbalance.

7. **Inspect coupling alignment (if accessible without LOTO).**
   Thermal growth after startup can cause temporary misalignment — check
   alignment at operating temperature if coupling type permits.

8. **Review comp3 last replacement date.** If > 62 days (average cycle),
   comp3 (mechanical assembly) is the most likely failure source.

9. **Collect vibration spectrum if portable analyzer is available.**
   Send spectrum to Reliability Engineering for interpretation.

10. **Document: vibration reading, bearing temps, machine age, comp3 last
    replacement date, and any audible abnormalities in work order.**

---

## Recommended Immediate Actions

| Confidence | Action |
|---|---|
| HIGH ≥ 80%, VIU > 55 | Stop machine at next safe opportunity. Issue comp3 inspection/replacement work order. Do not operate above p95 threshold for more than one shift. |
| HIGH ≥ 80%, VIU 49–55 | Reduce machine load by 20%. Schedule comp3 inspection within 4 hours. Assign technician to monitor physically. |
| MEDIUM 50–79% | Check alignment and bolt torque. Reduce speed if resonance suspected. Re-evaluate after 30 minutes. |
| LOW < 50% | Log event. Check for loose fasteners on next PM walkdown. |

---

## When to Escalate

Escalate to Mechanical Maintenance Lead and take machine offline immediately if:
- Vibration exceeds 60 VIU (approaching historical maximum for catastrophic
  failures in this fleet)
- Vibration increases by > 10 VIU in less than one hour
- Any visible cracking of welds, base plate, or machine frame
- Loose foundation bolt discovered during walkdown
- Audible metallic impact (fragment in rotating assembly)
- Bearing temperature > 100°C with rising vibration

---

## References
- `lockout_tagout_procedure.md` — mandatory before mechanical work
- `equipment_spec_model1.md` through `equipment_spec_model4.md`
- `work_order_template.md`
- ISO 10816-3 — Vibration evaluation of industrial machines > 15 kW
- ISO 13373-1 — Condition monitoring and diagnostics of machines
- CSA Z1000 — Occupational Health and Safety Management
