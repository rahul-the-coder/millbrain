# Equipment Specification — Model1
**MillBrain Reference Document | Paper Manufacturing Plant**

---

## Equipment Overview

Model1 machines are Class II industrial rotating equipment used primarily as
main drive motors and refiner assemblies on the wet end of the paper machine.
In the plant fleet, Model1 units are distributed across pulp refiners,
approach flow pumps, and press section drives. Fleet composition: approximately
25 machines of this type across the plant.

**Age profile:** Fleet mean 11.3 years, range 0–20 years. Model1 machines in
the 16–20 year bracket should be flagged for capital replacement planning.

---

## Normal Operating Ranges

All values derived from 2015 full-year telemetry (876,100 hourly readings).
Use p5–p95 as the normal operating envelope for alarm threshold setting.

### Voltage
| Metric | Value |
|---|---|
| Mean | 170.78 V |
| Std deviation | 15.56 V |
| p5 (lower normal limit) | **145.54 V** |
| p95 (upper normal limit) | **196.63 V** |
| Historical minimum | 97.33 V |
| Historical maximum | 255.12 V |

### Rotation
| Metric | Value |
|---|---|
| Mean | 446.37 RPM |
| Std deviation | 52.95 RPM |
| p5 (lower normal limit) | **357.82 RPM** |
| p95 (upper normal limit) | **531.43 RPM** |
| Historical minimum | 138.43 RPM |
| Historical maximum | 659.03 RPM |

### Pressure
| Metric | Value |
|---|---|
| Mean | 101.27 PSI |
| Std deviation | 11.46 PSI |
| p5 (lower normal limit) | **83.85 PSI** |
| p95 (upper normal limit) | **120.94 PSI** |
| Historical minimum | 56.73 PSI |
| Historical maximum | 185.95 PSI |

### Vibration
| Metric | Value |
|---|---|
| Mean | 40.44 VIU |
| Std deviation | 5.41 VIU |
| p5 (lower normal limit) | **31.88 VIU** |
| p95 (upper normal limit) | **49.55 VIU** |
| Historical minimum | 19.24 VIU |
| Historical maximum | 70.59 VIU |

---

## Component Specifications and Lifespan

| Component | Description | Avg replacement interval | Observed range |
|---|---|---|---|
| comp1 | Main drive motor / VFD assembly | **61.1 days** | 11–492 days |
| comp2 | Bearing and coupling assembly | **57.2 days** | 5–349 days |
| comp3 | Mechanical/refiner plate assembly | **62.0 days** | 15–371 days |
| comp4 | Mechanical seal assembly | **61.6 days** | 15–395 days |

> The high standard deviation in replacement intervals reflects the difference
> between proactive (scheduled PM) and reactive (run-to-failure) maintenance
> approaches. Machines with intervals in the top quartile (> 120 days) have
> consistently produced comp1 and comp3 failures.

---

## Error-to-Failure Correlation (This Model Class)

| Error | Primary associated failure | Reliability |
|---|---|---|
| error1 (voltage anomaly) | comp1 | 95.8% — inspect comp1 within 24h |
| error2 + error3 (rotation + pressure) | comp2 | 98.8% — stop and inspect |
| error4 (vibration excess) | comp3 | 97.7% — high urgency |
| error5 (composite anomaly) | comp4 | 98.3% — seal replacement imminent |

---

## Maintenance Intervals

| Task | Interval | Notes |
|---|---|---|
| comp1 inspection | Every 60 days | Check VFD capacitors, motor insulation resistance, terminal torque |
| comp2 replacement | Every 57 days | Grease-lubricated bearings; check coupling element at same time |
| comp3 inspection | Every 60 days | Check refiner plate gap, balance weights, alignment |
| comp4 seal replacement | Every 61 days | Inspect seal flush water quality; check shaft runout at seal |
| Full alignment check | Every 90 days | Use laser alignment tool; record as-found and as-left values |
| Vibration baseline survey | Every 30 days | Use portable analyzer; compare to last survey |
| Electrical termination torque check | Every 6 months | VFD cabinet, motor junction box, MCC |

---

## Known Issues — Model1

1. **VFD DC bus capacitor degradation** on units > 12 years old. Symptoms: 
   error1 (voltage low) during motor starts, increasing frequency over weeks.
   Action: Proactive capacitor replacement at 12-year mark rather than waiting
   for failure.

2. **Bearing housing fretting** on comp2 at the drive-end bearing seat.
   Caused by micro-movement under load. Inspect bore for discoloration at
   each comp2 replacement. Sleeve repair required if fretting > 0.05 mm.

3. **Refiner plate (comp3) accelerated wear** on units processing high-
   consistency pulp (> 4.5% Cv). Reduce comp3 inspection interval to 45 days
   when running above 4% consistency.

4. **Seal flush water hardness.** Toronto municipal water hardness causes
   scale buildup on comp4 seal faces over time. Recommend deionized water
   for seal flush on Model1 units to extend seal life to 75+ days.

---

## Safety Notes

- All work on this equipment requires LOTO per `lockout_tagout_procedure.md`
- Minimum two-person crew for comp1 (motor) replacement (weight > 50 kg)
- Hydraulic seals (comp4) retain pressure after electrical isolation — bleed
  seal flush circuit before opening any gland fittings
- Nip point hazard on refiner disc: verify disc is fully stopped (0 RPM in PI)
  before opening refiner housing
