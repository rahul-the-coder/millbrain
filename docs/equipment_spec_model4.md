# Equipment Specification — Model4
**MillBrain Reference Document | Paper Manufacturing Plant**

---

## Equipment Overview

Model4 machines are utility and auxiliary drives used on white water pumps,
vacuum pumps, wire and felt conditioner drives, and chemical dosing systems.
They operate at variable loads and are frequently started and stopped, making
them more susceptible to electrical and coupling wear than continuously-running
equipment. Fleet composition: approximately 25 machines.

**Age profile:** Model4 includes the largest concentration of older machines —
29 machines in the 16–20 year age bracket, making this the highest-risk model
class for age-related comp1 (VFD/motor) failures.

---

## Normal Operating Ranges

All values derived from 2015 full-year telemetry.

### Voltage
| Metric | Value |
|---|---|
| Mean | 170.77 V |
| Std deviation | 15.50 V |
| p5 (lower normal limit) | **145.61 V** |
| p95 (upper normal limit) | **196.47 V** |
| Historical minimum | 102.64 V |
| Historical maximum | 245.83 V |

> **Note:** Model4 has the highest historical minimum voltage floor (102.64 V)
> and the lowest maximum (245.83 V) of any model, consistent with auxiliary
> drives operating on dedicated sub-circuits with better isolation from plant
> power disturbances.

### Rotation
| Metric | Value |
|---|---|
| Mean | 446.71 RPM |
| Std deviation | 52.57 RPM |
| p5 (lower normal limit) | **358.94 RPM** |
| p95 (upper normal limit) | **531.23 RPM** |
| Historical minimum | 167.10 RPM |
| Historical maximum | 683.49 RPM |

### Pressure
| Metric | Value |
|---|---|
| Mean | 100.67 PSI |
| Std deviation | 10.86 PSI |
| p5 (lower normal limit) | **83.59 PSI** |
| p95 (upper normal limit) | **118.77 PSI** |
| Historical minimum | 51.24 PSI |
| Historical maximum | 174.79 PSI |

### Vibration
| Metric | Value |
|---|---|
| Mean | 40.34 VIU |
| Std deviation | 5.36 VIU |
| p5 (lower normal limit) | **31.83 VIU** |
| p95 (upper normal limit) | **49.28 VIU** |
| Historical minimum | 14.88 VIU |
| Historical maximum | 71.95 VIU |

---

## Component Specifications and Lifespan

| Component | Description | Avg replacement interval | Observed range |
|---|---|---|---|
| comp1 | Main drive motor / VFD assembly | **61.1 days** | 11–492 days |
| comp2 | Bearing and coupling assembly | **57.2 days** | 5–349 days |
| comp3 | Mechanical assembly / pump impeller | **62.0 days** | 15–371 days |
| comp4 | Mechanical seal assembly | **61.6 days** | 15–395 days |

---

## Error-to-Failure Correlation

| Error | Primary associated failure | Reliability |
|---|---|---|
| error1 (voltage anomaly) | comp1 | 95.8% |
| error2 + error3 (rotation + pressure) | comp2 | 98.8% |
| error4 (vibration excess) | comp3 | 97.7% |
| error5 (composite anomaly) | comp4 | 98.3% |

---

## Maintenance Intervals

| Task | Interval | Notes |
|---|---|---|
| comp1 inspection | Every 60 days | Frequent start/stop cycles stress VFD IGBT modules — check for fault history |
| comp2 replacement | Every 57 days | Check coupling spider element for compression set at each comp2 maintenance |
| comp3 inspection | Every 62 days | Inspect pump impeller for erosion (white water service) and cavitation pitting |
| comp4 seal replacement | Every 61 days | Verify seal flush valve is open before startup after any maintenance |
| Bearing lubrication | Every 30 days | White water pump bearings: purge and repack; do not over-grease |
| VFD filter cleaning | Every 45 days | Frequent starts increase drive heat cycling and filter fouling rate |
| Coupling spider inspection | Every 57 days | Coincide with comp2 maintenance |

---

## Known Issues — Model4

1. **Frequent start/stop VFD stress.** Auxiliary drives that cycle on/off
   more than 6 times per hour experience accelerated VFD IGBT degradation.
   Install soft-start timers if cycle rate exceeds this. Review VFD fault log
   at each comp1 inspection for overcurrent events on start.

2. **White water pump impeller erosion (comp3).** White water service with
   fibres, fines, and fillers erodes cast impellers. Impeller wear causes
   performance curve shift — monitor pump performance against curve monthly.
   Replace impeller when flow drops > 10% from design at constant pressure.

3. **Coupling spider fatigue cracking.** Polyurethane coupling spiders on
   high-cycle drives show fatigue cracking after 45–60 days. Inspect at each
   comp2 maintenance; replace if any cracking is visible.

4. **Seal face contamination from treated white water.** Chemical additives
   (retention aids, biocides) in white water can deposit on comp4 seal faces.
   Flush seal with fresh water for 5 minutes before shutdown to prevent
   deposit buildup.

5. **Motor capacitor degradation on aged units.** The 29 Model4 machines in
   the 16–20 year bracket are at high risk of run capacitor failure. This
   manifests as error1 (voltage anomaly) during startup. Proactive capacitor
   replacement program recommended for all units > 15 years.

---

## Safety Notes

- All work requires LOTO per `lockout_tagout_procedure.md`
- White water pumps: white water system must be drained and isolated before
  opening pump casing — white water is under process pressure
- Vacuum pump: verify vacuum is broken and system is at atmospheric pressure
  before any seal or impeller work
- Chemical dosing pumps: identify chemical before any work; refer to SDS.
  Full PPE (chemical-resistant gloves, face shield) for any chemical dosing
  pump maintenance
