# Equipment Specification — Model2
**MillBrain Reference Document | Paper Manufacturing Plant**

---

## Equipment Overview

Model2 machines are mid-frame industrial drives used primarily on the dry end
of the paper machine — dryer cylinder drives, size press drives, and calender
stack drives. They operate at moderate speeds under sustained load with lower
process fluid exposure than Model1. Fleet composition: approximately 25 machines
of this type.

**Age profile:** The Model2 fleet includes several units in the 18–20 year
range, the oldest being 20 years. These require elevated monitoring frequency
and should be considered for capital replacement review.

---

## Normal Operating Ranges

All values derived from 2015 full-year telemetry (876,100 hourly readings).

### Voltage
| Metric | Value |
|---|---|
| Mean | 170.72 V |
| Std deviation | 15.51 V |
| p5 (lower normal limit) | **145.57 V** |
| p95 (upper normal limit) | **196.57 V** |
| Historical minimum | 98.34 V |
| Historical maximum | 250.87 V |

### Rotation
| Metric | Value |
|---|---|
| Mean | 446.81 RPM |
| Std deviation | 52.53 RPM |
| p5 (lower normal limit) | **358.81 RPM** |
| p95 (upper normal limit) | **531.57 RPM** |
| Historical minimum | 173.38 RPM |
| Historical maximum | 670.72 RPM |

### Pressure
| Metric | Value |
|---|---|
| Mean | 101.22 PSI |
| Std deviation | 11.38 PSI |
| p5 (lower normal limit) | **83.81 PSI** |
| p95 (upper normal limit) | **120.92 PSI** |
| Historical minimum | 57.40 PSI |
| Historical maximum | 170.86 PSI |

### Vibration
| Metric | Value |
|---|---|
| Mean | 40.39 VIU |
| Std deviation | 5.38 VIU |
| p5 (lower normal limit) | **31.87 VIU** |
| p95 (upper normal limit) | **49.39 VIU** |
| Historical minimum | 19.48 VIU |
| Historical maximum | 71.75 VIU |

---

## Component Specifications and Lifespan

| Component | Description | Avg replacement interval | Observed range |
|---|---|---|---|
| comp1 | Main drive motor / VFD assembly | **61.1 days** | 11–492 days |
| comp2 | Bearing and coupling assembly | **57.2 days** | 5–349 days |
| comp3 | Mechanical/drive train assembly | **62.0 days** | 15–371 days |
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
| comp1 inspection | Every 60 days | Inspect VFD thermal management; check motor cooling fan and filter |
| comp2 replacement | Every 57 days | High-temp grease required for dryer section bearing environments |
| comp3 inspection | Every 60 days | Check coupling alignment after any dryer cylinder change |
| comp4 seal replacement | Every 61 days | Steam environment degrades seal elastomers faster — inspect at 50 days |
| Alignment check | Every 90 days | Thermal growth critical in dryer section; check at operating temperature |
| Vibration baseline | Every 30 days | |
| Motor megohm test | Every 6 months | Steam environment accelerates insulation degradation |

---

## Known Issues — Model2

1. **Seal elastomer degradation in dryer section steam environment.** comp4
   seals on dryer cylinder drives should be inspected at 50 days rather than
   61 days due to elevated ambient temperature (typically 55–70°C in dryer hood).

2. **Drive shaft fretting on older units (> 15 years).** Dryer cylinder
   drive shafts develop fretting corrosion at coupling keyways. Inspect
   keyway at each comp3 maintenance; apply anti-seize compound.

3. **High-temperature motor insulation failure** on units aged > 18 years.
   Dryer section ambient temperature accelerates winding insulation aging.
   Schedule motor megohm test every 6 months. Replace motor proactively if
   insulation resistance < 10 MΩ.

4. **False error1 during steam cloud events.** Condensation ingress into
   voltage transmitter conduit causes transient false low-voltage readings.
   Seal transmitter conduit entries on dryer section machines.

---

## Safety Notes

- All work requires LOTO per `lockout_tagout_procedure.md`
- Dryer section machines: steam supply must be isolated in addition to
  electrical LOTO. Verify steam pressure is zero before approaching dryer
  cylinder journal bearings
- Surface temperatures on dryer cylinder housings can exceed 150°C — use
  appropriate PPE (heat-resistant gloves, face shield)
- Confined space precautions apply for dryer hood access
