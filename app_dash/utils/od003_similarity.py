"""Guarded adapter for the SS200 experimental event-only ranking candidate."""
from smartscout_data.independent.od003_rank import KEY, FEATURES, prepare, rank

def rank_records(rows, record_id, model, weights=None):
    if model not in ("M2", "M3", "M4"):
        raise ValueError("M1 remains frozen; select an experimental model")
    if any(r.get("schema") != "wyscout-functional-v1" or r.get("minutes") is not None for r in rows):
        raise ValueError("OD003 event-only records required")
    lookup = {tuple(r[k] for k in KEY): r for r in rows}
    if len(lookup) != len(rows):
        raise ValueError("Duplicate identity")
    prepared = prepare(rows)
    reference = next((k for k, r in lookup.items() if r["record_id"] == record_id), None)
    if reference is None or not any(k == reference for k, _, _ in prepared):
        raise ValueError("Reference not eligible")
    results = rank(prepared, reference, model, weights)
    return [(lookup[k], score) for k, score in results]
