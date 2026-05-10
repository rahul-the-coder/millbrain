# Error1 — Voltage Anomaly
**MillBrain Troubleshooting Guide | Paper Manufacturing Plant**

---

## What This Error Means

Error1 is triggered when the drive voltage on a machine falls outside the
monitored operating envelope. In a paper mill context, this typically affects
main drive motors on refiners, pulp pumps, press rolls, and dryer cylinder
drives. Voltage anomalies indicate problems in the electrical supply chain —
from incoming transformer feed through the Variable Frequency Drive (VFD) to
the motor terminals.

This is the most frequently occurring error in the fleet (1,010 occurrences
in 2015, 25.8% of all logged errors).

**Correlation with component failure:**
Error1 precedes **comp1 failures 95.8% of the time** within a 24-hour window.
When error1 is active, treat comp1 (main drive motor / VFD assembly) as the
primary suspect. Do not wait for a second event.

---

## Normal Operating Range

Based on fleet telemetry across all 100 machines (2015 full-year data):

| Metric | Value |
|---|---|
| Mean voltage | 170.8 V |
| Normal range (p5–p95) | **145.5 V — 196.6 V** |
| Historical minimum | 97.3 V |
| Historical maximum | 255.1 V |

> **Threshold for error1:** Reading sustained below 145.5 V or above 196.6 V
> for two consecutive scan cycles triggers this alarm.

---

## Symptoms to Watch For

- Voltage reading in SCADA/PI trending below 145 V or above 197 V
- VFD fault light or fault code on local panel
- Motor running hot (bearing temps elevated)
- Audible hum change or tonal shift from the drive motor
- Rotation dropping simultaneously (may coincide with error2)
- Nuisance tripping of motor protection relay

---

## Common Root Causes

### 1. VFD Fault or Degradation
The most common cause. VFD capacitors degrade over time, particularly in
machines with age > 10 years. Check VFD fault log for DC bus undervoltage,
overcurrent, or IGBT fault codes.

### 2. Loose or Corroded Power Connections
Vibration in the mill environment loosens terminal connections at the motor
junction box and VFD cabinet. Resistance at loose connections causes voltage
drop under load.

### 3. Incoming Power Quality Issues
Grid disturbances, voltage sags during large motor starts elsewhere on the
floor, or a failing plant transformer feeding this section. Check whether
multiple machines triggered error1 simultaneously — if yes, it is a supply
issue, not individual machine fault.

### 4. Motor Winding Degradation
Winding insulation breakdown causes impedance changes that produce voltage
irregularities. More common in machines aged 15–20 years. Requires megohm
testing to confirm.

### 5. Power Supply to Instrumentation
Occasionally error1 is a sensor/signal fault rather than a true electrical
problem. Verify by cross-referencing the physical voltmeter at the panel.

---

## Step-by-Step Diagnostic Procedure

**BEFORE ANY ELECTRICAL WORK — Complete LOTO per `lockout_tagout_procedure.md`**

1. **Note the direction of anomaly** — is voltage low, high, or oscillating?
   Check PI historian for the 2-hour trend before alarm.

2. **Check if other machines on the same bus tripped simultaneously.**
   If yes → escalate to Electrical Maintenance as a supply issue. Do not
   proceed with individual machine diagnosis.

3. **Inspect VFD control panel.** Read and record all active fault codes.
   Clear faults and observe whether voltage recovers or fault re-triggers.

4. **Check terminal connections at the VFD output and motor junction box.**
   Look for discoloration (heat), corrosion, or physically loose lugs.
   Torque to spec if needed (refer to equipment spec sheet for model-specific
   torque values).

5. **Measure actual voltage at motor terminals with calibrated meter.**
   Compare to PI reading. A discrepancy > 5 V suggests a sensor/transmitter
   fault, not a real electrical problem.

6. **If voltage is confirmed low:** Check incoming power at VFD input.
   Normal supply should be within ±5% of nameplate. If supply is within spec,
   the VFD is the likely fault.

7. **If voltage is confirmed high:** Check VFD braking resistor, bus voltage
   regulation settings, and whether regenerative load is feeding back.

8. **Inspect motor for heat.** Use IR thermometer on motor housing and
   bearing caps. Readings > 80°C (drive end) warrant motor inspection.

9. **Document all readings in the work order before resetting.**

---

## Recommended Immediate Actions

| Confidence | Action |
|---|---|
| HIGH (≥ 80%) | Issue work order for comp1 inspection. Do not defer. Average time to failure after error1 is < 24 hours in 95.8% of cases. |
| MEDIUM (50–79%) | Increase monitoring frequency to 15-min intervals. Assign technician to do a physical walkdown within 2 hours. |
| LOW (< 50%) | Log the event. Monitor next scan cycle. Clear alarm if voltage has recovered. No immediate field action required. |

---

## When to Escalate

Escalate to Electrical Maintenance Lead immediately if:
- Multiple machines show error1 simultaneously → plant power quality event
- VFD fault code indicates IGBT failure → risk of catastrophic drive failure
- Motor megohm test reads < 1 MΩ → winding failure imminent
- Voltage oscillating rapidly (not stable low/high) → possible loose connection arcing

---

## References
- `lockout_tagout_procedure.md` — mandatory before any electrical work
- `equipment_spec_model1.md` through `equipment_spec_model4.md` — model-specific voltage specs
- `work_order_template.md` — use for all corrective actions
- NFPA 70E — Standard for Electrical Safety in the Workplace
- CSA Z462 — Workplace Electrical Safety (Canadian equivalent)
