"""Synthetic-only read-only boundary. Unknown fields are rejected everywhere.
source_commit identifies the accepted scientific baseline, not this adapter's commit.
"""
from math import isfinite, fsum
from .role_contract import ROLES, DIMENSIONS, SOURCE_BLOB, multidimensional_rank

SOURCE_COMMIT = "7eea59882dd6df431c91569c38a9059a694bbb94"
MODE = "SYNTHETIC_ONLY"
FIELDS = {"contract_version","mode","source_commit","taxonomy_blob","role","budget_eur","weights","rows"}
ROW_FIELDS = {"player_id","family","value_eur","dimensions"}

def _fields(obj, keys):
    if type(obj) is not dict or set(obj) != set(keys):
        raise ValueError("invalid or unknown fields")

def _number(value, upper=None):
    if type(value) not in (int,float):
        raise ValueError("expected numeric value")
    try:
        valid = isfinite(value) and value >= 0 and (upper is None or value <= upper)
    except OverflowError:
        valid = False
    if not valid:
        raise ValueError("numeric value out of range")
    return value

def adapt(request):
    _fields(request,FIELDS)
    if type(request["contract_version"]) is not int or request["contract_version"] != 2:
        raise ValueError("unsupported contract version")
    for key,expected in (("mode",MODE),("source_commit",SOURCE_COMMIT),("taxonomy_blob",SOURCE_BLOB)):
        if type(request[key]) is not str or request[key] != expected:
            raise ValueError("invalid provenance or mode")
    role = request["role"]
    if type(role) is not str or role not in ROLES:
        raise ValueError("unknown role")
    budget = _number(request["budget_eur"])
    weights = request["weights"]
    _fields(weights,DIMENSIONS)
    weights = {k:_number(weights[k],1) for k in DIMENSIONS}
    if abs(fsum(weights.values())-1)>1e-9:
        raise ValueError("invalid weight sum")
    if type(request["rows"]) is not list:
        raise ValueError("rows must be a list")
    families = {r["family"] for r in ROLES.values()}
    rows, seen = [], set()
    for row in request["rows"]:
        _fields(row,ROW_FIELDS)
        p = row["player_id"]
        if type(p) is not str or not p.startswith("SYN-") or not p[4:].strip() or p != p.strip() or p in seen:
            raise ValueError("invalid or duplicate synthetic identity")
        seen.add(p)
        family = row["family"]
        if type(family) is not str or family not in families:
            raise ValueError("unknown family")
        value = row["value_eur"]
        if value is not None:
            _number(value)
        dims = row["dimensions"]
        _fields(dims,DIMENSIONS)
        dims = {k:None if dims[k] is None else _number(dims[k],1) for k in DIMENSIONS}
        rows.append(dict(player_id=p,family=family,value_eur=value,dimensions=dims))
    # Core coverage tolerance can admit a missing tiny positive weight.
    # Enforce exact positive-weight missingness at the boundary, retaining
    # core exclusion precedence for family and budget.
    eligible, excluded = multidimensional_rank(rows,weights,budget,role)
    kept = []
    for item in eligible:
        if any(weights[k]>0 for k in item["missing"]):
            excluded.append(dict(player_id=item["player_id"],reason="missing_weighted_dimension"))
        else:
            kept.append(item)
    excluded.sort(key=lambda r:r["player_id"])
    return dict(contract_version=2,mode=MODE,source_commit=SOURCE_COMMIT,
                taxonomy_blob=SOURCE_BLOB,role=role,budget_eur=budget,
                weights=dict(weights),eligible=kept,excluded=excluded)
