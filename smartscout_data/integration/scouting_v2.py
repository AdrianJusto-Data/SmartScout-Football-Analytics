"""Read-only consumer; no arbitrary row input, no legacy fallback."""
from decimal import Decimal
from math import isfinite
from smartscout_data.science.adapter_v2 import adapt, MODE, SOURCE_COMMIT
from smartscout_data.science.role_contract import ROLES, SOURCE_BLOB, DIMENSIONS
from .synthetic_fixture import rows_for, manifest_digest, SCENARIOS, PRESET

def enabled(synthetic, next_flag):
    if synthetic not in (None,"0","1") or next_flag not in (None,"0","1"):
        raise ValueError("invalid feature flags")
    if next_flag=="1" and synthetic!="1":
        raise ValueError("Dash Next requires synthetic mode")
    return next_flag=="1"

def options():
    return dict(roles={k:v["family"] for k,v in ROLES.items()},
                dimensions=list(DIMENSIONS), scenarios=list(SCENARIOS),
                preset=dict(PRESET), fixture_digest=manifest_digest())

def rank(*, scenario, role, budget_meur, weights, synthetic, next_flag):
    if not enabled(synthetic,next_flag):
        raise ValueError("Dash Next disabled")
    if type(budget_meur) not in (int,float):
        raise ValueError("invalid budget")
    try:
        valid=isfinite(budget_meur) and budget_meur>=0
    except OverflowError:
        valid=False
    if not valid:
        raise ValueError("invalid budget")
    eur=Decimal(str(budget_meur))*1000000
    if eur != eur.to_integral_value():
        raise ValueError("budget must resolve to whole EUR")
    result=adapt(dict(contract_version=2,mode=MODE,source_commit=SOURCE_COMMIT,
                      taxonomy_blob=SOURCE_BLOB,role=role,budget_eur=int(eur),
                      weights=weights,rows=rows_for(scenario)))
    return dict(scenario=scenario,fixture_digest=manifest_digest(),result=result)
