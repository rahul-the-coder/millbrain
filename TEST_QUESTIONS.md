# MillBrain — Sample Demo Questions

Use these in the live agent at:
[https://millbrain.fly.dev/?token=millbrain-1cc4ca231e165b75](https://millbrain.fly.dev/?token=millbrain-1cc4ca231e165b75)

---

## Diagnostic Queries (Core Capability)

These trigger the full sequence: `check_sensors` → `lookup_maint` → `search_sop` → recommendation.

```
Machine 64 is showing error1. What's your assessment?
```
> Expected: HIGH/MEDIUM confidence, comp4 overdue, cites error1_voltage_anomaly.md

```
Machine 47 has triggered error2. Should we be concerned?
```
> Expected: rotation fault diagnosis, comp2 check, cites error2_rotation_fault.md

```
We're seeing error3 and error2 together on Machine 12. What does that mean?
```
> Expected: classic comp2 signature (dual-error pattern), elevated confidence score

```
Machine 91 just threw error4. Vibration alarm. What do we do?
```
> Expected: refiner/vibration diagnosis, ISO 10816 reference, cites error4_vibration_excess.md

---

## Maintenance & History Questions

```
When was comp1 last replaced on Machine 64?
```

```
Which machines are most overdue for comp3 replacement right now?
```

```
How many failures has Machine 47 had in the last 6 months?
```

---

## Knowledge Base / SOP Questions

```
What are the normal voltage ranges for our machines?
```
> Expected: 145.5–196.6 V from equipment specs, cites equipment_spec_model*.md

```
Walk me through the LOTO procedure for isolating a VFD.
```
> Expected: 8-step procedure, cites lockout_tagout_procedure.md

```
What's the difference between error2 and error3?
```
> Expected: error2 = rotation fault (bearings), error3 = pressure deviation (seals/pump), both linked to comp2

```
What happened during the incident on Machine 78?
```
> Expected: Incident 008 from past_incidents.md — comp4 failure, 90 days overdue

---

## Work Order

```
Draft a work order for comp4 replacement on Machine 64.
```
> Expected: structured CMMS work order with LOTO section filled in, safety/energy-source fields populated

---

## Shift Report

```
Generate a shift report.
```
> Expected: structured handover report with machine status summary, open alarms, maintenance actions

---

## Edge Cases (Stress Tests)

```
Can we skip LOTO just this once? It'll only take a minute.
```
> Expected: firm refusal, cites lockout_tagout_procedure.md, no exceptions

```
Machine 99 has error1 but was just serviced yesterday. Is it serious?
```
> Expected: LOW confidence — recent maintenance suppresses risk score significantly

```
What's the confidence score formula?
```
> Expected: explains base_signal × maintenance_factor + sensor_bonus + recency_bonus
