# Error3 — Pressure Deviation
**MillBrain Troubleshooting Guide | Paper Manufacturing Plant**

---

## What This Error Means

Error3 is triggered when the system pressure reading falls outside the
monitored operating envelope. In a paper mill context, pressure is monitored
across pulp pump discharge headers, hydraulic actuator circuits, refiner
plate loading systems, press roll hydraulics, and white water seal flush
systems. A pressure deviation indicates a hydraulic or fluid system problem
— seal leaks, pump degradation, blocked filters, valve faults, or hydraulic
line damage.

Error3 accounts for 838 occurrences in 2015 (21.4% of all logged errors).

**Correlation with component failure:**
- **comp2 failure: 98.8%** — error3 preceded comp2 failure in 98.8% of cases.
  This is identical to error2's comp2 correlation because the two errors almost
  always co-occur when a bearing or seal on a pump assembly is failing.
- **comp4 failure: 11.7%** — error3 is the second-strongest signal for comp4.
- comp1 failure: 6.2% secondary signal.

> **Critical pattern:** When error3 appears alongside error2, treat as a
> near-certain comp2 (bearing/seal assembly) failure in progress. When error3
> appears with error5, suspect comp4 (mechanical seal).

---

## Normal Operating Range

Based on fleet telemetry across all 100 machines (2015 full-year data):

| Model | Mean (PSI) | Normal range p5–p95 (PSI) | Max recorded (PSI) |
|---|---|---|---|
| model1 | 101.3 | **83.9 — 120.9** | 185.9 |
| model2 | 101.2 | **83.8 — 120.9** | 170.9 |
| model3 | 100.7 | **83.7 — 118.7** | 182.1 |
| model4 | 100.7 | **83.6 — 118.8** | 174.8 |

> **Threshold for error3:** Reading sustained below the model's p5 or above
> the p95 for two consecutive scan cycles triggers this alarm.

---

## Symptoms to Watch For

- Pressure dropping slowly over a shift (seal degradation signature)
- Sudden pressure loss (line rupture, catastrophic seal failure)
- Pressure hunting (oscillating between low and normal) — stuck or worn valve
- PI trend showing pressure declining while pump speed is constant or increasing
- Fluid leak visible at pump seal gland, hydraulic fitting, or manifold
- Pump cavitation noise (crackling/rattling from pump housing)
- White water or process fluid at machine base drain

---

## Common Root Causes

### 1. Mechanical Seal Degradation (Most Common)
Pump shaft seals wear with run hours. A degrading seal allows process fluid
to bypass, reducing system pressure. The seal gland will be wet or dripping
before full failure. This is the root cause in the majority of comp2 failures
where error3 co-occurs with error2.

### 2. Pump Cavitation
Suction-side pressure drop causes vapor bubble formation at the impeller.
Cavitation degrades impeller over time and causes erratic pressure readings.
Causes include: low tank level, blocked suction filter, overly restrictive
suction piping, or excessive pump speed for the system curve.

### 3. Blocked or Fouled Filter / Strainer
Plug or partial blockage downstream of the pump increases differential
pressure; upstream of the pump (suction side) it causes cavitation. Check
differential pressure indicators on all in-line strainers.

### 4. Valve Malfunction
A partially-closed control valve, stuck check valve, or failed relief valve
can produce pressure deviations not related to the pump or seal. Check valve
positions in DCS against intended setpoints.

### 5. Hydraulic Line Damage
Fitting fatigue, hose degradation, or mechanical damage (e.g., fork truck
contact) can cause slow or sudden pressure loss. Inspect the hydraulic
circuit for wet spots, staining, or visible hose bulging.

### 6. Pressure Transmitter Drift or Fouling
Process fluid fouling on the transmitter diaphragm can cause drift. Cross-
reference with any local pressure gauge in the circuit before acting on the
alarm.

---

## Step-by-Step Diagnostic Procedure

**BEFORE ANY WORK ON PRESSURIZED SYSTEMS — Complete LOTO per `lockout_tagout_procedure.md`**
**Note: Hydraulic circuits retain stored energy after electrical isolation.
Verify hydraulic pressure is at zero before opening any fittings.**

1. **Determine direction of deviation.** Low pressure (leak, cavitation,
   blocked suction) versus high pressure (blocked discharge, valve stuck
   closed) require different responses.

2. **Check if error2 (rotation fault) is also active.**
   If yes → comp2 failure in progress. Stop machine, issue work order.

3. **Walk the machine.** Look for visible fluid leaks at pump seal, fittings,
   hoses, and manifold. Check floor drains for abnormal discharge.

4. **Check suction strainer differential pressure gauge.** If ΔP > 15 PSI
   above clean baseline, strainer requires cleaning.

5. **Observe pump suction pressure.** If suction pressure is low (< 5 PSI
   gauge on centrifugal pumps), suspect cavitation. Check suction tank level
   and suction line valve position.

6. **Verify control valve positions in DCS.** Confirm actual valve position
   matches commanded position. Valve positioner faults can cause pressure
   deviations with no mechanical cause.

7. **Check pump seal gland.** Minor weeping is within tolerance. Steady drip
   (> 10 drops/min) or spray indicates imminent seal failure.

8. **Cross-reference transmitter with local gauge.** A > 5 PSI discrepancy
   between PI reading and local gauge suggests transmitter fouling or
   calibration drift.

9. **Document findings, last seal replacement date (comp2), and hydraulic
   circuit inspection results in work order.**

---

## Recommended Immediate Actions

| Confidence | Action |
|---|---|
| HIGH ≥ 80% — error3 + error2 active | Prepare for planned stop. Issue comp2 (seal/bearing) replacement work order. Expect < 24h to failure. |
| HIGH ≥ 80% — error3 alone, pressure low | Check seal gland immediately. If dripping, isolate machine and replace seal. |
| MEDIUM 50–79% | Clean suction strainer, verify valve positions, recheck in 30 minutes. |
| LOW < 50% | Check transmitter calibration. Log event. Monitor next two scan cycles. |

---

## When to Escalate

Escalate to Mechanical Maintenance Lead immediately if:
- Steady hydraulic fluid leak that cannot be isolated with valves
- Pump suction pressure drops to zero (loss of prime risk)
- Pressure drops > 30 PSI below normal in < 5 minutes (rapid seal failure)
- Any hydraulic fluid on hot surfaces (fire risk)
- Cavitation noise persists after suction conditions are corrected

---

## References
- `lockout_tagout_procedure.md` — mandatory; note hydraulic stored energy
- `error2_rotation_fault.md` — companion guide (co-occurs in comp2 failures)
- `error5_composite_anomaly.md` — if multiple sensors deviate simultaneously
- `equipment_spec_model1.md` through `equipment_spec_model4.md`
- `work_order_template.md`
