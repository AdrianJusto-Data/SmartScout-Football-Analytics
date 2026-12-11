"""Exploratory decision support, not a calibrated recruitment probability."""
import math

def recommend(candidates, weights):
    """Candidates: unique string id and criteria scores in [0,1].
    Missing active criteria exclude a candidate; no imputation.
    Scores must be supplied by separately validated adapters.
    """
    if not weights or any(not isinstance(k,str) or not k or not math.isfinite(v) or v < 0 for k,v in weights.items()):
        raise ValueError("Invalid criteria weights")
    active = {k:v for k,v in weights.items() if v > 0}
    if not active:
        raise ValueError("At least one active criterion required")
    scale = max(active.values())
    normalized = {k:v/scale for k,v in active.items()}
    total = math.fsum(normalized.values())
    seen, ranked, excluded = set(), [], []
    for row in candidates:
        key = row["id"]
        if not isinstance(key,str) or not key or key in seen:
            raise ValueError("Invalid or duplicate candidate identity")
        seen.add(key)
        scores = row["scores"]
        missing = [k for k in active if scores.get(k) is None]
        for k in active:
            v = scores.get(k)
            if v is not None and (not math.isfinite(v) or not 0 <= v <= 1):
                raise ValueError("Criterion outside [0,1]")
        if missing:
            excluded.append({"id":key,"missing":sorted(missing)})
            continue
        contributions = {k:normalized[k]/total*scores[k] for k in active}
        ranked.append({"id":key,"score":math.fsum(contributions.values()),"contributions":contributions})
    ranked.sort(key=lambda r:(-r["score"],r["id"]))
    return {"ranked":ranked,"excluded":sorted(excluded,key=lambda r:r["id"])}
