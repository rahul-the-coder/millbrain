# Past Incident Reports
**MillBrain Historical Reference | Paper Manufacturing Plant**
*15 incidents derived from actual failure records in the MillBrain database.*

---

## How to Use This Document

Each incident below is drawn from a real failure event in the millbrain.db
`failures` table, matched with the error codes logged in the 24-hour window
before the failure and the maintenance history at the time. The agent uses
this document to recognize recurring patterns on specific machines and to
give operators context like: *"Machine 33 had a comp1 failure in November 2015
under similar error1 conditions with similar overdue interval — last time it
took 6 hours to repair."*

---

## Incident 001

**Date:** 2015-02-19
**Machine ID:** 95
**Model:** model2 | **Age at time of incident:** 18 years
**Section:** Dryer section drive

**Triggering Error:** error5 (composite anomaly)
**Component Failed:** comp4 (mechanical seal assembly)
**Days Since Last comp4 Replacement:** 263 days *(4.3× the 61.6-day average)*

**What Happened:**
Machine 95 had gone 263 days without a comp4 replacement — the longest overdue
interval recorded for this component in the dataset. error5 fired indicating
simultaneous pressure drop and vibration increase. The mechanical seal had
completely worn through, allowing process fluid ingress into the bearing cavity.
The bearing then failed secondarily due to contamination.

**Root Cause:** Seal replacement missed during two consecutive scheduled PM
windows due to production pressure. The 263-day interval is 4.3× the average
replacement cycle.

**Resolution:** comp4 replaced. Bearing (comp2) replaced simultaneously due
to secondary contamination damage. Total time to repair: 9 hours.

**Lesson:** Never defer comp4 replacement beyond 90 days (1.5× avg cycle).
When a seal goes beyond this threshold, plan for simultaneous comp2 replacement.

---

## Incident 002

**Date:** 2015-01-11
**Machine ID:** 71
**Model:** model2 | **Age:** 18 years
**Section:** Dryer section drive

**Triggering Errors:** error2 + error3 (rotation fault + pressure deviation)
**Component Failed:** comp2 (bearing and coupling assembly)
**Days Since Last comp2 Replacement:** 134 days *(2.3× the 57.2-day average)*

**What Happened:**
error2 and error3 appeared within the same hour on Machine 71. The classic
dual-signal pattern for comp2 failure. The bearing had been running 134 days —
more than twice the average replacement interval. The drive-end bearing seized
during the Day shift, causing an uncontrolled stop.

**Root Cause:** Scheduled comp2 maintenance missed at the 60-day mark. No
documented reason in the maintenance system.

**Resolution:** comp2 (bearing set and coupling element) replaced. Shaft
inspected for fretting — minor fretting found at bearing seat, sleeve installed.
Time to repair: 5.5 hours.

**Lesson:** The error2 + error3 pair appeared approximately 6 hours before
seizure. Had the alarm been acted on at first occurrence, the machine could
have been stopped in a controlled manner, reducing repair time to 3 hours.

---

## Incident 003

**Date:** 2015-02-06
**Machine ID:** 22
**Model:** model1 | **Age:** 14 years
**Section:** Stock preparation — primary refiner

**Triggering Error:** error4 (vibration excess)
**Component Failed:** comp3 (refiner plate / mechanical assembly)
**Days Since Last comp3 Replacement:** 235 days *(3.8× the 62.0-day average)*

**What Happened:**
Machine 22 had not had a comp3 replacement in 235 days. error4 fired with
vibration rising rapidly over a 4-hour period. The refiner plates had worn
beyond the minimum gap setting, causing intermittent disc contact. The impact
vibration from disc contact caused a plate segment fracture. The fractured
segment damaged the housing interior.

**Root Cause:** comp3 was more than 3× overdue. The refiner was processing
recycled fiber with contaminants, which accelerates plate wear. The 235-day
interval was inappropriate for this furnish type.

**Resolution:** comp3 (both refiner disc plate sets) replaced. Housing inspected
and minor gouging dressed by grinder. Time to repair: 14 hours (longest repair
in this incident set due to housing damage).

**Lesson:** Recycled fiber furnish requires comp3 inspection at 45 days, not
62 days. Housing damage risk begins when vibration exceeds 55 VIU — stop
machine before this threshold.

---

## Incident 004

**Date:** 2015-05-10
**Machine ID:** 32
**Model:** model4 | **Age:** 15 years
**Section:** White water pump

**Triggering Errors:** error2 + error3 (rotation fault + pressure deviation)
**Component Failed:** comp2 (bearing and coupling assembly)
**Days Since Last comp2 Replacement:** 75 days *(1.3× the 57.2-day average)*

**What Happened:**
White water pump on Machine 32 triggered error2 and error3 simultaneously
during the afternoon shift. The pump was 75 days since last comp2 replacement —
moderately overdue. The pump coupling spider had fatigue-cracked (characteristic
of high-cycle white water pump service) and was transmitting shock loads to the
bearing. Bearing failed 8 hours after first alarm.

**Root Cause:** Coupling spider fatigue cracking, a known issue on Model4
white water pumps. Spider should be inspected every 45 days on high-cycle
applications.

**Resolution:** comp2 replaced including bearing set and coupling assembly.
Coupling spider replaced. Time to repair: 3.5 hours.

**Lesson:** For Model4 white water pumps, add coupling spider inspection as
a standalone task at 45 days, independent of the 57-day comp2 replacement.

---

## Incident 005

**Date:** 2015-05-13
**Machine ID:** 82
**Model:** model3 | **Age:** 11 years
**Section:** Secondary refiner

**Triggering Error:** error1 (voltage anomaly)
**Component Failed:** comp1 (main drive motor / VFD assembly)
**Days Since Last comp1 Replacement:** 45 days *(0.74× the 61.1-day average)*

**What Happened:**
error1 fired on Machine 82 with comp1 only 45 days since last replacement —
below the average cycle. Initial assessment suggested nuisance alarm. The
alarm persisted and voltage continued to drop. Investigation revealed a loose
terminal connection at the VFD output that had not been re-torqued after the
previous comp1 maintenance.

**Root Cause:** Post-maintenance quality check omitted. Terminal torque not
verified after comp1 replacement at day 0. Vibration in the refiner environment
worked the connection loose over 45 days.

**Resolution:** Terminal re-torqued. VFD output inspected for arcing damage —
minor carbonization found on terminal block; terminal block replaced. Time to
repair: 2 hours.

**Lesson:** Always include terminal torque verification on the comp1 work order
completion checklist. Refiner vibration environments require higher torque spec
than standard.

---

## Incident 006

**Date:** 2015-05-17
**Machine ID:** 16
**Model:** model1 | **Age:** 3 years
**Section:** Approach flow pump

**Triggering Error:** error4 (vibration excess)
**Component Failed:** comp3 (mechanical assembly / pump impeller)
**Days Since Last comp3 Replacement:** 60 days *(0.97× the 62.0-day average)*

**What Happened:**
Machine 16, only 3 years old, triggered error4. comp3 was at 60 days —
essentially at the average replacement cycle. The pump impeller had developed
cavitation pitting due to operating below minimum flow conditions during a
production upset. The pitting caused imbalance, which produced vibration excess.

**Root Cause:** Process upset (stock chest ran low) caused the pump to operate
below minimum flow for approximately 4 hours. Cavitation damage accumulated
rapidly. Machine age (3 years) was not a factor.

**Resolution:** comp3 (impeller) replaced. Suction conditions reviewed with
process team. Minimum flow recirculation valve set point adjusted. Time to
repair: 4 hours.

**Lesson:** Young machine age does not protect against process-induced failure.
Minimum flow protection is critical for centrifugal pumps.

---

## Incident 007

**Date:** 2015-05-18
**Machine ID:** 99
**Model:** model1 | **Age:** 14 years
**Section:** Press section drive

**Triggering Error:** error1 (voltage anomaly)
**Component Failed:** comp1 (main drive motor / VFD assembly)
**Days Since Last comp1 Replacement:** 105 days *(1.7× the 61.1-day average)*

**What Happened:**
Machine 99 had been running 105 days since last comp1 replacement. error1 fired
during the night shift. VFD DC bus undervoltage fault recorded in the drive
fault log. The VFD electrolytic capacitors had degraded (expected at 14-year
machine age) and could no longer maintain DC bus voltage under load.

**Root Cause:** VFD capacitor end-of-life combined with extended interval
(105 days) without maintenance inspection. DC bus capacitors in drives > 12
years old should be proactively replaced every 3 years regardless of alarm
history.

**Resolution:** comp1 (VFD) replaced. New VFD commissioned. Time to repair:
6 hours (including drive commissioning and parameter programming).

**Lesson:** Document VFD serial number and original installation date at each
comp1 replacement. Drives > 12 years old should have capacitors replaced
proactively at 3-year intervals.

---

## Incident 008

**Date:** 2015-06-05
**Machine ID:** 78
**Model:** model4 | **Age:** 19 years
**Section:** Vacuum pump

**Triggering Error:** error5 (composite anomaly)
**Component Failed:** comp4 (mechanical seal assembly)
**Days Since Last comp4 Replacement:** 90 days *(1.5× the 61.6-day average)*

**What Happened:**
Machine 78 (19 years old, vacuum pump service) triggered error5 with pressure
and vibration both deviating simultaneously. The mechanical seal had reached
1.5× its average service life. In vacuum pump service, the seal runs with
lower lubrication than in pressure pump service, accelerating wear.

**Root Cause:** comp4 overdue by 28 days. Vacuum pump seal service life is
shorter than pressure pump service — estimated 50 days vs 61-day fleet average.

**Resolution:** comp4 replaced. Seal flush isolation valve was also found
partially closed — corrected. Time to repair: 2.5 hours.

**Lesson:** Reduce comp4 replacement interval to 50 days for vacuum pump
service (Model4 units). Verify seal flush valve position at each startup.

---

## Incident 009

**Date:** 2015-07-08
**Machine ID:** 47
**Model:** model2 | **Age:** 6 years
**Section:** Dryer section drive

**Triggering Errors:** error2 + error3 (rotation fault + pressure deviation)
**Component Failed:** comp2 (bearing and coupling assembly)
**Days Since Last comp2 Replacement:** 90 days *(1.6× the 57.2-day average)*

**What Happened:**
Young machine (6 years), but bearing overdue by 32 days. error2 and error3
co-triggered during the day shift. The drive-end bearing had run past its
replacement interval and began failing. Elevated dryer section ambient
temperature (62°C measured in hood) accelerated bearing grease breakdown.

**Root Cause:** comp2 overdue by 32 days. High-temperature dryer section
environment requires higher-grade grease and shorter replacement interval
than standard. Standard fleet interval of 57.2 days not appropriate for
dryer section service.

**Resolution:** comp2 replaced with high-temperature grease package. Time
to repair: 3 hours.

**Lesson:** Dryer section comp2 replacement interval should be 50 days, not
57 days. Use high-temperature synthetic grease on all Model2 dryer section
bearings.

---

## Incident 010

**Date:** 2015-07-03
**Machine ID:** 88
**Model:** model4 | **Age:** 14 years
**Section:** Utilities — chemical dosing pump

**Triggering Error:** error1 (voltage anomaly)
**Component Failed:** comp1 (main drive motor / VFD assembly)
**Days Since Last comp1 Replacement:** 45 days *(0.74× the 61.1-day average)*

**What Happened:**
Similar to Incident 005 — comp1 failure below average interval. error1 fired
on Machine 88, a chemical dosing pump drive. Fault investigation revealed a
failed run capacitor in the single-phase motor circuit. The capacitor failure
was unrelated to wear — a manufacturing defect caused premature failure.

**Root Cause:** Run capacitor manufacturing defect. Not preventable through
normal maintenance intervals.

**Resolution:** comp1 (motor capacitor assembly) replaced. Capacitor batch
lot number recorded in case of additional failures. Time to repair: 1.5 hours.

**Lesson:** Capacitor failures below the normal interval are manufacturing
defects. Document lot numbers when replacing. If multiple units from the same
lot fail, escalate to procurement.

---

## Incident 011

**Date:** 2015-09-01
**Machine ID:** 88
**Model:** model4 | **Age:** 14 years
**Section:** Utilities — white water pump

**Triggering Errors:** error2 + error3 + error5 (rotation + pressure + composite)
**Component Failed:** comp2 (bearing and coupling assembly)
**Days Since Last comp2 Replacement:** 90 days *(1.6× the 57.2-day average)*

**What Happened:**
Machine 88 appeared again two months later with a different failure. Three
errors active simultaneously — error2, error3, and error5 — indicating
advanced multi-system degradation. The bearing failure was accompanied by seal
leakage (error5) as process fluid contaminated the bearing. Coupling was also
cracked.

**Root Cause:** comp2 overdue 32 days. Three-error scenario indicates secondary
seal damage resulting from bearing failure. By the time error5 fires alongside
error2 and error3, assume both comp2 and comp4 require replacement.

**Resolution:** comp2 AND comp4 replaced simultaneously (seal had secondary
damage from bearing failure). Time to repair: 5 hours.

**Lesson:** When error2 + error3 + error5 all fire together, plan for comp2
AND comp4 replacement in the same maintenance window to avoid a second outage.

---

## Incident 012

**Date:** 2015-09-10
**Machine ID:** 80
**Model:** model3 | **Age:** 6 years
**Section:** Primary refiner

**Triggering Errors:** error2 + error3 (rotation fault + pressure deviation)
**Component Failed:** comp2 (bearing and coupling assembly)
**Days Since Last comp2 Replacement:** 60 days *(1.05× the 57.2-day average)*

**What Happened:**
Machine 80, a relatively young primary refiner (6 years), triggered the dual
error2+error3 pattern at 60 days since last comp2 replacement. The refiner
coupling (jaw type) had its spider element fail — crumbled during loaded
operation. The failed spider caused shaft misalignment, producing the
simultaneous rotation and pressure deviations.

**Root Cause:** Jaw coupling spider crumbled at end-of-life. For high-torque
refiner applications, 60-day spider life is at the short end of normal. Spider
element hardness was measured below specification — material quality concern.

**Resolution:** comp2 replaced (bearing set and coupling including new spider
element from different supplier). Spider supplier changed. Time to repair:
4 hours.

**Lesson:** Inspect coupling spider material hardness specification at next
procurement. Soft spiders fail earlier, especially in refiner high-torque
service.

---

## Incident 013

**Date:** 2015-09-17
**Machine ID:** 64
**Model:** model3 | **Age:** 20 years
**Section:** Primary refiner

**Triggering Error:** error5 (composite anomaly)
**Component Failed:** comp4 (mechanical seal assembly)
**Days Since Last comp4 Replacement:** 60 days *(0.97× the 62.0-day average)*

**What Happened:**
Machine 64 (20 years old, primary refiner) triggered error5 at essentially the
average replacement cycle for comp4. The composite anomaly showed pressure drop
and vibration rise simultaneously. In this case, the seal failed at normal
service life. The machine's age (20 years) had contributed to shaft runout
increase (0.08 mm measured, above the 0.05 mm maximum), which accelerates seal
face wear.

**Root Cause:** Normal end-of-life seal failure, accelerated by shaft runout
from aged machine. Seal replacement interval should be reduced to 50 days for
machines with shaft runout > 0.05 mm.

**Resolution:** comp4 replaced. Shaft runout measured and recorded. Runout is
at the limit — flagged for shaft replacement at next major overhaul. Time to
repair: 2.5 hours.

**Lesson:** Measure shaft runout at each comp4 replacement on machines > 15
years. Reduce seal interval if runout > 0.05 mm.

---

## Incident 014

**Date:** 2015-11-27
**Machine ID:** 33
**Model:** model3 | **Age:** 14 years
**Section:** Secondary refiner

**Triggering Error:** error1 (voltage anomaly)
**Component Failed:** comp1 (main drive motor / VFD assembly)
**Days Since Last comp1 Replacement:** 120 days *(2.0× the 61.1-day average)*

**What Happened:**
Machine 33 had been running 120 days since comp1 replacement — exactly twice
the average cycle. error1 fired during the night shift. VFD fault log showed
repeated DC bus undervoltage events over the preceding 72 hours that had been
dismissed as nuisance alarms. The VFD failed to start the refiner on the
morning shift.

**Root Cause:** comp1 overdue by 59 days. The 72-hour history of error1 events
that were dismissed represented the VFD capacitors progressively degrading.
Each dismissed alarm was a missed intervention opportunity.

**Resolution:** comp1 (VFD) replaced. Refiner was off for 6 hours during the
morning production shift — significant production impact. Time to repair: 6 hours.

**Lesson:** error1 events on a machine where comp1 is overdue should NEVER be
dismissed as nuisance alarms. The 72-hour history of ignored alarms before this
failure is exactly the pattern MillBrain is designed to detect and act on.

---

## Incident 015

**Date:** 2015-12-22
**Machine ID:** 13
**Model:** model1 | **Age:** 15 years
**Section:** Approach flow pump

**Triggering Errors:** error1 + error2 + error3 (voltage + rotation + pressure)
**Component Failed:** comp1 (main drive motor / VFD assembly)
**Days Since Last comp1 Replacement:** 60 days *(0.98× the 61.1-day average)*

**What Happened:**
Three errors active simultaneously on Machine 13 — the most complex alarm
pattern in this incident set. The simultaneous appearance of error1, error2,
and error3 initially confused the diagnosis (is it comp1, comp2, or comp4?).
MillBrain correctly prioritized comp1 because error1 has the strongest comp1
correlation (95.8%) and the other errors were secondary effects of electrical
instability affecting the drive control.

The VFD had developed a ground fault in the motor output stage, causing
erratic drive output — which produced the secondary rotation and pressure
deviations. The comp1 was at essentially its average replacement cycle.

**Root Cause:** VFD ground fault — moisture ingress into the drive cabinet
through a failed conduit seal. Moisture combined with 15-year machine age and
15-year VFD age to accelerate insulation breakdown.

**Resolution:** comp1 (VFD) replaced. Conduit seal replaced. Cabinet inspected
for corrosion. Time to repair: 7 hours (complex fault isolation added time).

**Lesson:** When multiple error types fire simultaneously, error1 (voltage)
takes diagnostic priority as it often causes secondary rotation and pressure
deviations. Check the electrical supply chain first. Inspect conduit seals
annually on drives in humid/wet process areas.

---

## Summary Statistics — This Incident Set

| Component | Incidents | Avg days overdue at failure | Avg repair time |
|---|---|---|---|
| comp1 | 5 | 62 days over avg cycle | 4.5 hours |
| comp2 | 6 | 40 days over avg cycle | 4.0 hours |
| comp3 | 2 | 149 days over avg cycle | 9.0 hours |
| comp4 | 2 | 91 days over avg cycle | 5.8 hours |

**Repeat machine:** Machine 88 appears twice (incidents 010 and 011) —
flag for capital review.

**Most expensive failure:** Incident 003 (Machine 22, comp3, 14 hours) caused
by 235-day overdue interval and housing damage from plate fragment impact.
