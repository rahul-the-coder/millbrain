# MillBrain — Problem Statement & Industry Context

## The Problem

Manufacturing plants run hundreds of machines continuously. When a machine raises an alarm, a maintenance technician must:

1. Identify which component is most likely failing
2. Pull the relevant troubleshooting procedure from a binder or shared drive
3. Check the maintenance log to see when the component was last replaced
4. Decide whether to isolate the machine or let it run
5. Write a work order and hand it to a supervisor for approval

In a busy plant this process takes 20–40 minutes per alarm — time during which the machine may be running toward a catastrophic failure, or unnecessarily stopped at significant production cost.

**The core tension:** acting too slowly risks equipment damage and safety incidents; acting too fast (stopping machines unnecessarily) costs production throughput.

---

## Why Existing Tools Fall Short

| Approach | Limitation |
|---|---|
| Traditional CMMS (SAP PM, Maximo) | Stores maintenance records but provides no diagnosis — the technician still has to reason from the data |
| Rules-based alarm systems | Trigger on fixed thresholds; cannot weigh maintenance history, sensor patterns, and historical failure rates together |
| Predictive ML models | Require months of labelled failure data to train; black-box outputs that operators don't trust; difficult to explain to regulators |
| General-purpose LLMs | No access to plant-specific data; hallucinate sensor thresholds and procedures |

---

## MillBrain's Approach

MillBrain combines three layers that none of the above provide on their own:

```
Live DB query (what is happening now)
        +
Confidence scoring (how serious is it)
        +
RAG over SOPs (what the procedure says)
        =
Actionable, cited, plant-specific recommendation
```

**Key design decisions:**
- **No ML model** — confidence scores are derived from historical error→failure correlations and maintenance cycle data. Fully explainable to operators and safety auditors.
- **RAG over internal SOPs** — the agent never invents procedures. Every recommendation cites a source document.
- **LOTO enforced** — the agent is hard-coded never to recommend skipping lockout/tagout. Safety rules are in the SOUL.md and cannot be overridden by user prompts.
- **Confidence capped at 0.99** — the system never claims certainty. Silent failures (4.2% of comp1 failures had no preceding errors) are acknowledged.

---

## Industry Relevance

### Predictive Maintenance Market
The global predictive maintenance market was valued at ~$28B in 2024 and is growing at ~25% CAGR. The largest barrier to adoption is not technology — it is **explainability and operator trust**.

MillBrain addresses this directly: every output names the source (database table, SOP document, past incident) so a technician can verify it in seconds.

### Paper & Pulp Manufacturing
Paper manufacturing is capital-intensive with high machine density. A single unplanned shutdown of a paper machine can cost $50,000–$500,000 per hour in lost production. The four primary failure modes in this dataset (voltage anomaly, rotation fault, pressure deviation, vibration excess) map directly to real failure patterns in:

- Variable Frequency Drives (VFDs)
- Rolling element bearings
- Mechanical seals and pump systems
- Refiner plates and vibration-sensitive rotating equipment

### Broader Applicability
The architecture is domain-agnostic. The same pattern (DB context + confidence scoring + RAG over SOPs + LLM reasoning) applies to:

- Oil & gas pipeline monitoring
- Pharmaceutical manufacturing (21 CFR Part 11 compliant audit trails)
- Semiconductor fab equipment
- Data center infrastructure management

---

## Safety Design

Every work order drafted by MillBrain includes a mandatory LOTO (Lockout/Tagout) section per OSHA 29 CFR 1910.147 and Ontario OHSA 8-step procedure. The agent will refuse to hand a work order to a technician if the energy-source isolation fields are blank.

This is not a feature — it is a hard constraint baked into the agent's identity (`SOUL.md`) that cannot be disabled through conversation.
