# Error2 — Rotation Fault
**MillBrain Troubleshooting Guide | Paper Manufacturing Plant**

---

## What This Error Means

Error2 is triggered when the rotation speed of a machine deviates outside
the monitored envelope. In a paper mill, rotation is monitored on motor
output shafts, refiner discs, pump impellers, press roll nips, and dryer
cylinder drives. A rotation fault indicates a mechanical or drive problem
affecting the ability of the equipment to maintain target speed.

Error2 is the second most common error in the fleet (988 occurrences in 2015,
25.2% of all errors). It almost always co-occurs with error3 (pressure
deviation) when a **comp2 (bearing/coupling assembly) failure** is developing.

**Correlation with component failure:**
- **comp2 failure: 98.8%** — error2 preceded comp2 failure in 98.8% of all
  comp2 events. This is the primary diagnostic signal for bearing and coupling
  failure.
- comp3 failure: 7.6% secondary signal
- comp4 failure: 10.6% secondary signal

> **Critical pattern:** When error2 and error3 appear together, the probability
> of imminent comp2 failure approaches 99%. Treat the pair as a Level 1 alert.

---

## Normal Operating Range

Based on fleet telemetry across all 100 machines (2015 full-year data):

| Metric | Value |
|---|---|
| Mean rotation | 446.5 RPM |
| Normal range (p5–p95) | **358 RPM — 531 RPM** |
| Historical minimum | 138 RPM |
| Historical maximum | 695 RPM |

> **Threshold for error2:** Reading sustained below 358 RPM or above 531 RPM
> for two consecutive scan cycles triggers this alarm.

---

## Symptoms to Watch For

- Speed trending down gradually over hours (classic bearing wear signature)
- Sudden speed drop (coupling failure or mechanical binding)
- Oscillating speed that does not stabilize (belt slip or load imbalance)
- Elevated bearing temperature (check bearing RTDs if available)
- Unusual noise: grinding, rumbling, or periodic knocking from the drive train
- Pressure dropping simultaneously (co-occurrence with error3)
- Increased motor current draw with reduced output speed

---

## Common Root Causes

### 1. Bearing Wear or Failure
The primary cause in this fleet. Bearings on high-cycle machines (comp2
replacement interval: avg 57.2 days) accumulate fatigue damage. Early-stage
bearing defects manifest as speed irregularity before progressing to seizure.
Machines with comp2 last replaced > 60 days ago are at elevated risk.

### 2. Belt Slip (V-belt or Synchronous Belt Drives)
Common on auxiliary drives. Belt slip produces speed drop under load without
increased motor current on the output side. Check belt tension with tension
meter; inspect for glazing or cracking.

### 3. Coupling Misalignment or Wear
Jaw couplings, gear couplings, and disc couplings all wear and can develop
angular or parallel misalignment. Misalignment causes speed fluctuation and
rapid bearing wear downstream.

### 4. Mechanical Binding
Foreign material in the process (wire, felt, paper broke) can impose sudden
mechanical load. Also check for product buildup on rotating components.

### 5. Load Imbalance
Uneven loading across a roll nip, refiner plate wear, or pump impeller
erosion can create cyclic load variation that causes rotation to fluctuate.

### 6. Speed Sensor / Encoder Fault
Pulse encoder or tachometer failure can produce false rotation readings.
Cross-reference with motor current — if current is normal and machine sounds
normal, suspect the sensor before the mechanical train.

---

## Step-by-Step Diagnostic Procedure

**BEFORE ANY MECHANICAL WORK — Complete LOTO per `lockout_tagout_procedure.md`**

1. **Check direction and stability of rotation deviation.**
   - Slow downward trend over hours → bearing wear (plan comp2 replacement)
   - Sudden drop → coupling failure or binding (stop machine immediately)
   - Oscillating → belt slip or load imbalance (reduce speed, inspect)

2. **Check if error3 (pressure) is also active on this machine.**
   If yes → high probability of comp2 failure. Escalate to Level 1.

3. **Listen at the machine.** Rumbling or grinding from the bearing housing
   confirms mechanical degradation. Periodic knocking (once per revolution)
   suggests coupling damage.

4. **Check bearing temperatures** with IR thermometer or bearing RTD readout.
   Normal bearing surface temp ≤ 70°C. > 90°C indicates active degradation.

5. **Inspect belt drive (if applicable).** Check tension, surface condition,
   and sheave alignment. Slack > 15mm deflection under standard thumb pressure
   indicates insufficient tension.

6. **Check encoder/tachometer signal** at the PLC input card. Verify pulse
   count is clean (no erratic spikes in the signal log).

7. **Review motor current trending.** If current is elevated with speed
   dropping, load has increased (mechanical binding or bearing seizure).
   If current is normal with speed dropping, check drive/sensor.

8. **Inspect coupling.** Visible jaw wear, element crumbling, or misalignment
   collar wear indicates coupling replacement required.

9. **Document all findings and comp2 last replacement date in work order.**

---

## Recommended Immediate Actions

| Confidence | Action |
|---|---|
| HIGH ≥ 80% — error2 + error3 both active | Stop machine at next safe break point. Issue comp2 replacement work order. Average time between error2+error3 co-occurrence and comp2 failure is < 24 hours. |
| HIGH ≥ 80% — error2 only, comp2 overdue | Schedule comp2 inspection within 4 hours. Do not allow unattended operation. |
| MEDIUM 50–79% | Reduce machine load by 20%. Increase monitoring. Assign technician walkdown within 2 hours. |
| LOW < 50% | Log event. Inspect belt and encoder during next scheduled PM. |

---

## When to Escalate

Escalate to Mechanical Maintenance Lead immediately if:
- Bearing temperature > 90°C and rising
- Audible metallic grinding from bearing housing
- Speed dropping more than 50 RPM below setpoint under normal load
- Coupling guard is hot to the touch
- Machine speed uncontrollable (drive at 100% command, speed still falling)

---

## References
- `lockout_tagout_procedure.md` — mandatory before any mechanical work
- `error3_pressure_deviation.md` — companion guide (co-occurs with error2 in comp2 failures)
- `equipment_spec_model1.md` through `equipment_spec_model4.md`
- `work_order_template.md`
- ISO 10816 — Mechanical Vibration, Evaluation of Machines
