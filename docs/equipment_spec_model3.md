# Equipment Specification — Model3
**MillBrain Reference Document | Paper Manufacturing Plant**

---

## Equipment Overview

Model3 machines are heavy-duty rotating equipment used on high-load
applications: primary and secondary refiners, stock preparation chest agitators,
and broke pulper drives. They are the highest-vibration class in the fleet due
to the mechanical nature of refining. Fleet composition: approximately 25
machines.

**Age profile:** Model3 fleet includes the two oldest machines in the plant
(20 years each — machines 64 and 80). These should be on the capital
replacement list. Two units are less than 6 years old and running well within
normal parameters.

---

## Normal Operating Ranges

All values derived from 2015 full-year telemetry.

### Voltage
| Metric | Value |
|---|---|
| Mean | 170.81 V |
| Std deviation | 15.49 V |
| p5 (lower normal limit) | **145.67 V** |
| p95 (upper normal limit) | **196.56 V** |
| Historical minimum | 100.19 V |
| Historical maximum | 249.07 V |

### Rotation
| Metric | Value |
|---|---|
| Mean | 446.51 RPM |
| Std deviation | 52.71 RPM |
| p5 (lower normal limit) | **358.59 RPM** |
| p95 (upper normal limit) | **531.28 RPM** |
| Historical minimum | 173.63 RPM |
| Historical maximum | 695.02 RPM |

> **Note:** Model3 has the highest observed maximum rotation (695 RPM) in
> the fleet. This occurs during unloaded refiner starts. Normal loaded
> operation is 400–500 RPM.

### Pressure
| Metric | Value |
|---|---|
| Mean | 100.67 PSI |
| Std deviation | 10.85 PSI |
| p5 (lower normal limit) | **83.69 PSI** |
| p95 (upper normal limit) | **118.74 PSI** |
| Historical minimum | 51.25 PSI |
| Historical maximum | 182.11 PSI |

### Vibration
| Metric | Value |
|---|---|
| Mean | 40.40 VIU |
| Std deviation | 5.36 VIU |
| p5 (lower normal limit) | **31.88 VIU** |
| p95 (upper normal limit) | **49.39 VIU** |
| Historical minimum | 16.22 VIU |
| Historical maximum | 76.79 VIU |

> **Note:** Model3 has the highest recorded vibration peak in the fleet
> (76.79 VIU). This was associated with a comp3 plate segment failure on a
> primary refiner. Monitor Model3 vibration aggressively — refiner plate
> failures can cascade to disc/housing damage within hours.

---

## Component Specifications and Lifespan

| Component | Description | Avg replacement interval | Observed range |
|---|---|---|---|
| comp1 | Main drive motor / VFD assembly | **61.1 days** | 11–492 days |
| comp2 | Bearing and coupling assembly | **57.2 days** | 5–349 days |
| comp3 | Refiner plate / mechanical assembly | **62.0 days** | 15–371 days |
| comp4 | Mechanical seal assembly | **61.6 days** | 15–395 days |

> **comp3 note for Model3:** Refiner plate wear rate depends heavily on pulp
> furnish. Softwood high-freeness pulp: 62-day avg. Recycled fiber with
> contaminants: reduce to 45-day inspection interval.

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
| comp1 inspection | Every 60 days | High starting torque on refiners stresses VFD — check DC bus voltage |
| comp2 replacement | Every 57 days | Synthetic grease required; mineral grease fails in refiner bearing temperatures (>75°C) |
| comp3 inspection / replacement | Every 62 days (softwood) / Every 45 days (recycled fiber) | Pull refiner plates; check disc gap; inspect housing for plate segment debris |
| comp4 seal replacement | Every 61 days | Dilution water quality critical; high-consistency stock can contaminate seal |
| Refiner disc gap check | Weekly | Record as-found gap; adjust per process requirements |
| Vibration baseline | Every 21 days | Shorter interval than other models due to high mechanical loading |
| Alignment check | Every 90 days | |

---

## Known Issues — Model3

1. **Refiner disc plate segment fracture.** Older units (> 15 years) have
   experienced plate segment fractures due to fatigue. Segment debris causes
   sudden high vibration and potential housing damage. Increase comp3 inspection
   to every 45 days on machines aged > 15 years.

2. **Motor thrust bearing overload.** Refiner disc axial forces can overload
   motor thrust bearings if disc gap is too tight. Verify gap is within
   specification before increasing motor load. Machines 64 and 80 (age 20)
   have had two thrust bearing failures each.

3. **Seal dilution water contamination.** Broke stock contamination in the
   seal flush water supply degrades comp4 seals rapidly. Check dilution water
   turbidity monthly. If NTU > 5, install inline strainer on dilution line.

4. **VFD overtemperature on high-load starts.** Refiners require soft-start
   sequencing. If VFD fan filter is fouled, overtemperature can cause error1
   during refiner loading. Clean VFD filters every 30 days on Model3.

---

## Safety Notes

- All work requires LOTO per `lockout_tagout_procedure.md`
- Refiner disc: verify disc is fully stopped (0 RPM in PI historian) AND
  physical rotation check before opening housing. Disc inertia is high —
  coast-down can take 3–5 minutes after power removal
- Refiner housing: maintain pressure before opening. Verify dilution water
  and process pressure are at zero
- Refiner plate edges are sharp — cut-resistant gloves mandatory for plate
  handling
- Minimum two-person crew for all comp3 (plate) work
