"""Invented constants only; no external data or legacy derivation."""
from hashlib import sha256
import json
from smartscout_data.science.role_contract import DIMENSIONS

FAMILIES = ("DF_Central","DF_Lateral","MF_Defensivo","MF_Ofensivo","FW_Banda","FW_Centro")
# Immutable tuples: identity, family, EUR, five supplied dimensions.
_ROWS = tuple(
    (f"SYN-DN-{i}-{j}", family, value, dims)
    for i, family in enumerate(FAMILIES)
    for j, (value, dims) in enumerate((
        (0, (.8,.7,.6,.5,.9)),
        (1000000, (.8,.7,.6,.5,.9)),
        (1000000, (.8,.7,.6,.5,.9)),
        (2000000, (.9,.8,.7,.6,None)),
        (None, (.5,.5,.5,.5,.5)),
    ))
)
SCENARIOS = ("fictional", "empty")
PRESET = tuple((k,.2) for k in DIMENSIONS)
def manifest_digest():
    return sha256(json.dumps(_ROWS, separators=(",",":"), ensure_ascii=True).encode("ascii")).hexdigest()

def rows_for(scenario):
    if type(scenario) is not str or scenario not in SCENARIOS:
        raise ValueError("unknown fictional scenario")
    return [dict(player_id=p,family=f,value_eur=v,dimensions=dict(zip(DIMENSIONS,d)))
            for p,f,v,d in (_ROWS if scenario=="fictional" else ())]
