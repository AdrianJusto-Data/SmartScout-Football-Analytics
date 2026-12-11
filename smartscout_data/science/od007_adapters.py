"""OD003 descriptive adapters; no inferred tactical labels or economic inputs."""
import json
from ..independent.od003_rank import prepare, FEATURES
from .tactical_m16 import tactical_fit
from .hybrid_m14 import recommend

UNITS = {f: ("events_per_100_accepted_events" if f.endswith("_per100_events") else "fraction") for f in FEATURES}

def cohort(rows, role):
    if role not in ("DF","MD","FW"):
        raise ValueError("Unsupported positional cohort")
    return [{"id":json.dumps(key, separators=(",",":")), "features":dict(zip(FEATURES,values))}
            for key,position,values in prepare(rows) if position == role]

def declared_fit(rows, role, requirements):
    """Each requirement explicitly declares the OD003 unit and numeric bounds."""
    bounds={}
    for feature, spec in requirements.items():
        if feature not in UNITS or spec["unit"] != UNITS[feature]:
            raise ValueError("Unsupported feature or unit")
        bounds[feature]=tuple(spec[k] for k in ("lower","upper","tolerance","weight"))
    result=tactical_fit(cohort(rows,role),bounds)
    return dict(result, role=role, scope="DESCRIPTIVE_ACCEPTED_EVENTS_ONLY")

def combine_descriptive(similarity, fit, weights):
    """Join independently supplied cosine [0,1] and declared-fit scores by exact ID."""
    if set(weights) - {"similarity","declared_fit"}:
        raise ValueError("Unsupported criterion")
    indexed={}
    for criterion, items in (("similarity",similarity),("declared_fit",fit)):
        seen=set()
        for row in items:
            key=row["id"]
            if key in seen: raise ValueError("Duplicate criterion identity")
            seen.add(key)
            indexed.setdefault(key,{})[criterion]=row["score"]
    result=recommend([{"id":key,"scores":scores} for key,scores in indexed.items()],weights)
    return dict(result,scope="DESCRIPTIVE_NOT_RECRUITMENT_PROBABILITY")
