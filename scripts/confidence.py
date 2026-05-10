"""
MillBrain — Confidence Scoring

Computes per-component failure risk given active errors, maintenance status,
sensor readings, and alarm recency.  Importable by context_builder.py.

Usage (demo):  python scripts/confidence.py
"""

from dataclasses import dataclass
from typing import Optional

# ── knowledge base (derived from data exploration) ────────────────────────────

# % of each failure type that was preceded by each error in the 24 h window.
# Source: scripts/explore_data.py  →  Section 3.
FAILURE_SIGNALS: dict[str, dict[str, float]] = {
    "comp1": {"error1": 0.958, "error3": 0.062, "error2": 0.052, "error4": 0.042, "error5": 0.036},
    "comp2": {"error2": 0.988, "error3": 0.988, "error5": 0.054, "error4": 0.054, "error1": 0.046},
    "comp3": {"error4": 0.977, "error2": 0.076, "error3": 0.053, "error5": 0.046, "error1": 0.038},
    "comp4": {"error5": 0.983, "error3": 0.117, "error2": 0.106, "error1": 0.056, "error4": 0.050},
}

# Average days between component replacements (per machine/component pair).
# Source: scripts/explore_data.py  →  Section 4.
AVG_REPLACEMENT_DAYS: dict[str, float] = {
    "comp1": 61.1,
    "comp2": 57.2,
    "comp3": 62.0,
    "comp4": 61.6,
}

# p5–p95 normal operating ranges by model.
# Source: scripts/explore_data.py  →  Section 1.
SENSOR_NORMALS: dict[str, dict[str, tuple[float, float]]] = {
    "model1": {"volt": (145.54, 196.63), "rotate": (357.82, 531.43), "pressure": (83.85, 120.94), "vibration": (31.88, 49.55)},
    "model2": {"volt": (145.57, 196.57), "rotate": (358.81, 531.57), "pressure": (83.81, 120.92), "vibration": (31.87, 49.39)},
    "model3": {"volt": (145.67, 196.56), "rotate": (358.59, 531.28), "pressure": (83.69, 118.74), "vibration": (31.88, 49.39)},
    "model4": {"volt": (145.61, 196.47), "rotate": (358.94, 531.23), "pressure": (83.59, 118.77), "vibration": (31.83, 49.28)},
}

COMPS = ["comp1", "comp2", "comp3", "comp4"]


# ── result dataclass ──────────────────────────────────────────────────────────

@dataclass
class ComponentRisk:
    component:             str
    confidence:            float          # final 0–1 score
    base_signal:           float          # strongest error→failure correlation
    maintenance_factor:    float          # multiplier from overdue / recent replacement
    sensor_bonus:          float          # additive: sensors outside normal range
    recency_bonus:         float          # additive: trigger fired repeatedly
    days_since_replacement: Optional[int] # None = no history
    avg_cycle_days:        float
    overdue_by_days:       Optional[int]  # positive = overdue, negative = early

    @property
    def confidence_pct(self) -> str:
        return f"{self.confidence * 100:.0f}%"

    @property
    def level(self) -> str:
        if self.confidence >= 0.80:
            return "HIGH"
        if self.confidence >= 0.50:
            return "MEDIUM"
        if self.confidence >= 0.20:
            return "LOW"
        return "NEGLIGIBLE"

    def explain(self) -> str:
        """One-line human-readable explanation of the score."""
        parts = [f"base signal {self.base_signal*100:.0f}%"]
        if self.maintenance_factor > 1.0:
            parts.append(f"maintenance boost ({self.maintenance_factor:.2f}×, "
                         f"{self.overdue_by_days}d overdue)")
        elif self.maintenance_factor < 1.0:
            parts.append(f"maintenance reduction ({self.maintenance_factor:.2f}×, "
                         f"replaced {self.days_since_replacement}d ago)")
        if self.sensor_bonus > 0:
            parts.append(f"sensor anomalies +{self.sensor_bonus:.2f}")
        if self.recency_bonus > 0:
            parts.append(f"repeated alarm +{self.recency_bonus:.2f}")
        return " | ".join(parts)


# ── scoring logic ─────────────────────────────────────────────────────────────

def _maintenance_factor(days_since: Optional[int], avg_cycle: float) -> tuple[float, Optional[int]]:
    """
    Returns (factor, overdue_by_days).
    >1.0 means higher risk (overdue), <1.0 means lower risk (recently replaced).
    """
    if days_since is None:
        return 1.0, None

    ratio       = days_since / avg_cycle
    overdue_by  = int(days_since - avg_cycle)

    if ratio > 1.5:
        return 1.35, overdue_by
    if ratio > 1.0:
        return 1.15, overdue_by
    if ratio < 0.25:
        return 0.30, overdue_by   # replaced very recently — very unlikely to fail
    if ratio < 0.50:
        return 0.65, overdue_by
    return 1.0, overdue_by


def _sensor_bonus(
    sensor_readings: dict[str, float],
    model: str,
    cap: float = 0.12,
) -> tuple[float, list[str]]:
    """
    Returns (bonus, list_of_anomaly_descriptions).
    +0.04 per sensor outside p5–p95, capped.
    """
    normals    = SENSOR_NORMALS.get(model, {})
    anomalies  = []
    for sensor, val in sensor_readings.items():
        bounds = normals.get(sensor)
        if bounds is None:
            continue
        lo, hi = bounds
        if val < lo:
            anomalies.append(f"{sensor} low ({val:.1f} < p5={lo:.1f})")
        elif val > hi:
            anomalies.append(f"{sensor} high ({val:.1f} > p95={hi:.1f})")
    bonus = min(len(anomalies) * 0.04, cap)
    return bonus, anomalies


def _recency_bonus(trigger_count_6h: int) -> float:
    """Extra weight when the same alarm fires multiple times in 6 h."""
    if trigger_count_6h >= 3:
        return 0.05
    if trigger_count_6h == 2:
        return 0.02
    return 0.0


def score_components(
    active_errors:          list[str],         # all errorIDs seen in last 24 h
    trigger_error:          str,               # the specific alarm that fired
    trigger_count_6h:       int,               # how many times trigger fired in last 6 h
    days_since_replacement: dict[str, Optional[int]],  # {comp: days} or None
    sensor_readings:        dict[str, float],  # {sensor: averaged_value}
    model:                  str,
) -> list[ComponentRisk]:
    """
    Score all 4 components and return them sorted by confidence descending.
    """
    # Guarantee trigger error is always included even if it arrived before 24h window
    all_errors = list(set(active_errors) | {trigger_error})

    s_bonus, _ = _sensor_bonus(sensor_readings, model)
    r_bonus     = _recency_bonus(trigger_count_6h)

    risks = []
    for comp in COMPS:
        signals   = FAILURE_SIGNALS[comp]
        avg_cycle = AVG_REPLACEMENT_DAYS[comp]

        # Strongest single-error signal among all currently active errors
        base = max((signals.get(e, 0.0) for e in all_errors), default=0.0)

        days_since  = days_since_replacement.get(comp)
        m_factor, overdue_by = _maintenance_factor(days_since, avg_cycle)

        confidence  = min(base * m_factor + s_bonus + r_bonus, 0.99)

        risks.append(ComponentRisk(
            component             = comp,
            confidence            = confidence,
            base_signal           = base,
            maintenance_factor    = m_factor,
            sensor_bonus          = s_bonus,
            recency_bonus         = r_bonus,
            days_since_replacement= days_since,
            avg_cycle_days        = avg_cycle,
            overdue_by_days       = overdue_by,
        ))

    return sorted(risks, key=lambda r: r.confidence, reverse=True)


# ── demo ──────────────────────────────────────────────────────────────────────

def _print_risks(label: str, risks: list[ComponentRisk]) -> None:
    print(f"\n{'─'*62}")
    print(f"  {label}")
    print(f"{'─'*62}")
    print(f"  {'Component':<10} {'Confidence':>11} {'Level':<12} Explanation")
    print(f"  {'─'*10} {'─'*11} {'─'*12} {'─'*26}")
    for r in risks:
        print(f"  {r.component:<10} {r.confidence_pct:>10}  {r.level:<12} {r.explain()}")


if __name__ == "__main__":
    print("=" * 62)
    print("MillBrain — Confidence Scoring Demo")
    print("=" * 62)

    # ── Scenario A: Classic high-confidence case ──────────────────
    # error1 fires, comp1 is overdue by 18 days, one sensor low.
    risks_a = score_components(
        active_errors          = ["error1"],
        trigger_error          = "error1",
        trigger_count_6h       = 1,
        days_since_replacement = {"comp1": 79, "comp2": 45, "comp3": 30, "comp4": 20},
        sensor_readings        = {"volt": 144.0, "rotate": 420.0, "pressure": 100.0, "vibration": 38.0},
        model                  = "model3",
    )
    _print_risks(
        "Scenario A — error1 active, comp1 overdue 18d, volt slightly low",
        risks_a,
    )

    # ── Scenario B: Dual-error comp2 pattern ─────────────────────
    # error2 AND error3 both active — classic comp2 failure signature.
    risks_b = score_components(
        active_errors          = ["error2", "error3"],
        trigger_error          = "error2",
        trigger_count_6h       = 3,
        days_since_replacement = {"comp1": 20, "comp2": 70, "comp3": 15, "comp4": 40},
        sensor_readings        = {"volt": 170.0, "rotate": 445.0, "pressure": 101.0, "vibration": 40.0},
        model                  = "model1",
    )
    _print_risks(
        "Scenario B — error2 + error3 active (comp2 signature), repeated alarm, comp2 overdue 13d",
        risks_b,
    )

    # ── Scenario C: Same error1, but comp1 just replaced ─────────
    # Maintenance history should suppress comp1 confidence.
    risks_c = score_components(
        active_errors          = ["error1"],
        trigger_error          = "error1",
        trigger_count_6h       = 1,
        days_since_replacement = {"comp1": 8, "comp2": 30, "comp3": 55, "comp4": 60},
        sensor_readings        = {"volt": 170.0, "rotate": 445.0, "pressure": 101.0, "vibration": 40.0},
        model                  = "model2",
    )
    _print_risks(
        "Scenario C — error1 active, but comp1 replaced only 8d ago (suppressed)",
        risks_c,
    )

    # ── Scenario D: Multiple sensor anomalies, ambiguous errors ──
    # No dominant error signal, but sensors are bad → moderate risk.
    risks_d = score_components(
        active_errors          = ["error3"],
        trigger_error          = "error3",
        trigger_count_6h       = 2,
        days_since_replacement = {"comp1": 40, "comp2": 38, "comp3": 42, "comp4": 95},
        sensor_readings        = {"volt": 140.0, "rotate": 540.0, "pressure": 125.0, "vibration": 52.0},
        model                  = "model4",
    )
    _print_risks(
        "Scenario D — error3 (weak signal), 4 sensors anomalous, comp4 very overdue",
        risks_d,
    )

    print(f"\n{'='*62}\n")
