# Lockout / Tagout (LOTO) Procedure
**MillBrain Safety Reference | Paper Manufacturing Plant**
**MANDATORY: This procedure must be referenced in every MillBrain work order.**

---

## Regulatory Basis

This procedure is written to comply with:
- **OSHA 29 CFR 1910.147** — The Control of Hazardous Energy (Lockout/Tagout)
- **Ontario Occupational Health and Safety Act (OHSA) R.R.O. 1990, Reg. 851** —
  Industrial Establishments, Sections 75–76 (Lockout)
- **CCOHS Guideline** — Hazardous Energy Control (Lockout/Tagout)
- **Paper Manufacturing Plant Health & Safety Standard HS-007** — Energy Isolation

**Applicability:** All maintenance, inspection, cleaning, and adjustment work
where unexpected energization or start-up could cause injury. This includes
all MillBrain-generated work orders for comp1 through comp4 maintenance.

---

## Definitions

| Term | Definition |
|---|---|
| Authorized Employee | Trained maintenance technician who applies the lockout device |
| Affected Employee | Operator whose machine will be locked out |
| Energy Source | Any electrical, hydraulic, pneumatic, gravitational, thermal, or chemical energy |
| LOTO Device | Padlock, hasp, lockout tag, or lockout station hardware |
| Zero Energy State | Confirmed state where all energy sources are at zero potential |

---

## Required Equipment

- Personal padlock (one per technician — **never share a padlock**)
- Lockout hasp (for multi-lock points)
- Lockout tags with technician name, date, and work order number
- Voltage tester / multimeter (CAT III rated minimum)
- Pressure gauge / pressure bleed tool
- Personal lockout station (if working away from MCC)

---

## LOTO Procedure — Eight Steps

### STEP 1 — Identify All Energy Sources
Before beginning, review the machine's Energy Isolation Diagram (posted on
equipment or available in Maximo). Identify ALL energy sources:
- Electrical supply (480V/600V motor, 120V controls, UPS circuits)
- Hydraulic circuits (stored pressure — does not de-energize with electrical isolation)
- Pneumatic circuits (compressed air actuators, air-operated valves)
- Steam supply (dryer section machines — Model2)
- Gravity / stored mechanical energy (elevated components, suspended loads)
- Process pressure (white water, stock, chemical lines)

### STEP 2 — Notify Affected Employees
Inform the operator and shift supervisor that the machine will be taken out
of service. Confirm the machine is at a safe stopping point. Note the time
in the work order.

### STEP 3 — Shut Down the Equipment
Use the normal stopping procedure for the machine. Do not de-energize abruptly
under load. Allow the machine to come to a full stop.

### STEP 4 — Isolate All Energy Sources
For each energy source identified in Step 1:
- **Electrical:** Open the main disconnect at the MCC. For VFD-driven equipment,
  open both the incoming supply disconnect and the VFD bypass disconnect.
- **Hydraulic:** Close the hydraulic isolation valve. Actuate the pressure
  bleed valve at the accumulator. Verify gauge reads zero.
- **Pneumatic:** Close the air isolation valve. Exhaust all downstream lines
  by actuating the manual vent.
- **Steam (Model2 dryer section):** Close steam supply isolation valve. Open
  steam trap bypass to confirm pressure is vented.
- **Process lines:** Close inlet and outlet isolation valves. Open drain valve.

### STEP 5 — Apply Lockout Devices
- Install your personal padlock on each isolation point.
- Install a lockout tag with: your name, date, time, and work order number.
- If multiple technicians are working, each installs their own padlock using
  a hasp — a machine cannot be re-energized until ALL locks are removed.
- Place the key in your personal possession (pocket, not a key box).

### STEP 6 — Release / Restrain Stored Energy
Stored energy does not disappear with electrical isolation:
- **Capacitors in VFDs:** Wait minimum 5 minutes after electrical isolation
  before opening VFD cabinet (DC bus capacitors retain charge).
- **Hydraulic accumulators:** Actuate bleed valve until pressure gauge reads
  zero. Block any component that could move under gravity.
- **Rotating equipment:** Confirm machine has come to complete stop. For high-
  inertia equipment (Model3 refiners), verify 0 RPM in PI historian — do not
  rely on motor silence alone.
- **Springs/counterweights:** Block or secure before removing fasteners.
- **Thermal energy:** Allow hot surfaces to cool before contact. Use IR
  thermometer; do not touch surfaces > 50°C without heat-resistant PPE.

### STEP 7 — Verify Zero Energy State (Test Before Touch)
Before beginning work, verify isolation is complete:
1. Attempt to start the machine using the normal start button — it must not start.
2. Use a calibrated voltage tester to verify zero voltage at motor terminals.
3. Use pressure gauge to verify hydraulic/pneumatic pressure is zero.
4. Check steam pressure gauge (Model2) reads zero.
5. Verify rotation is zero by attempting to manually rotate a coupling or
   shaft by hand (equipment must be freely moveable with no stored energy).

**Do not proceed until all checks confirm zero energy state.**

### STEP 8 — Perform Work
Maintenance work may now proceed. If the scope of work changes and new energy
sources are identified, return to Step 1.

---

## Re-energization Procedure

When maintenance is complete and the machine is ready to return to service:

1. Confirm all tools, materials, and personnel are clear of the machine.
2. Remove all lockout devices (each technician removes their own padlock).
3. Remove all lockout tags.
4. Notify the operator and shift supervisor that the machine is ready.
5. Return isolation points to their normal operating positions.
6. Test-run the machine before returning to full production load.
7. Record completion time in the work order.

---

## Special Situations

### Group LOTO (Multiple Technicians)
Use a group lockout hasp at each isolation point. Each technician installs
their own padlock. The machine cannot be re-energized until all padlocks are
removed. One technician is designated as the Group LOTO Coordinator.

### Shift Change During LOTO
Before leaving shift, the outgoing technician must transfer their lock:
1. Incoming technician installs their padlock on the hasp.
2. Outgoing technician removes their padlock.
3. Shift transfer is documented in the work order and shift log.
4. Do not leave a machine in LOTO with only the outgoing technician's lock.

### Complex / Multi-Energy Machines
For machines with more than 5 energy isolation points, a written Machine-
Specific LOTO Procedure (MSLP) is required. MillBrain work orders for
Model3 refiner maintenance will reference the MSLP document for that unit.

---

## Compliance and Training

- All authorized employees must complete LOTO training annually.
- LOTO equipment (padlocks, tags, hasps) must be inspected quarterly.
- Any LOTO violation must be reported to the Health & Safety representative
  and the plant manager. LOTO violations are a terminable offence.
- Annual LOTO audits are conducted by the H&S committee.

---

## References
- OSHA 29 CFR 1910.147
- Ontario OHSA R.R.O. 1990, Reg. 851, Sections 75–76
- CCOHS: Hazardous Energy Control — Lockout/Tagout
- CSA Z460 — Control of Hazardous Energy: Lockout and Other Methods
- Plant H&S Standard HS-007
- `work_order_template.md` — LOTO must be cited in every corrective work order
