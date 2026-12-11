"""Descriptive fit to declared requirements, not inferred tactical ability."""
import math
from .hybrid_m14 import recommend

def tactical_fit(candidates, requirements):
    """Requirements map feature to (lower, upper, tolerance, weight).
    All values use the same declared units as candidate features.
    Outside the target interval, fit declines linearly to zero at tolerance.
    """
    if not requirements:
        raise ValueError("Empty requirements")
    weights = {}
    for key, (lo, hi, tol, weight) in requirements.items():
        if not all(math.isfinite(v) for v in (lo,hi,tol,weight)) or lo > hi or tol <= 0 or weight < 0:
            raise ValueError("Invalid requirement")
        weights[key] = weight
    rows = []
    for candidate in candidates:
        scores = {}
        for key,(lo,hi,tol,weight) in requirements.items():
            if not weight:
                continue
            value = candidate["features"].get(key)
            if value is None:
                continue
            if not math.isfinite(value):
                raise ValueError("Nonfinite feature")
            distance = max(lo-value, value-hi, 0)
            scores[key] = max(0, 1-distance/tol)
        rows.append({"id":candidate["id"],"scores":scores})
    return recommend(rows,weights)
