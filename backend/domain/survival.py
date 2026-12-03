"""Product-limit estimate with right-censored workshop observations."""
from collections import Counter

from core.errors import DomainError


def curve(records, confidence=.8):
    failures = Counter(row["observed_days"] for row in records if row["done"])
    censoring = Counter(row["observed_days"] for row in records if not row["done"])
    if len(records) < 15 or sum(failures.values()) < 7:
        raise DomainError(409, "At least 15 observed repairs and seven completions are needed in this cohort")
    at_risk = len(records)
    still_open = 1.0
    points = []
    finish_day = None
    for day in sorted(set(failures) | set(censoring)):
        completed = failures[day]
        withdrawn = censoring[day]
        still_open *= (at_risk - completed) / at_risk
        points.append({"day": day, "at_risk": at_risk, "completed": completed,
                       "censored": withdrawn, "probability_completed": round(1 - still_open, 6)})
        if finish_day is None and 1 - still_open >= confidence:
            finish_day = day
        at_risk -= completed + withdrawn
    return {"confidence": confidence, "duration_days": finish_day, "sample_count": len(records),
            "censored_count": sum(censoring.values()), "curve": points}
