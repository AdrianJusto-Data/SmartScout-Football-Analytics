"""Strict OD003 row consumer; validation does not authorize activation."""
import math
from utils.od003_presentation import ACTIVITY, RATIOS, metric_groups

SCHEMA = "wyscout-functional-v1"
LEAGUES = {364:"England",795:"Spain",524:"Italy",412:"France",426:"Germany"}
IDENTITY = ("source","season","competition_id","team_id","player_id")
FIELDS = set(IDENTITY + ACTIVITY + tuple(RATIOS) + (
    "schema","player_name","team_name","league_name","position_group",
    "minutes","appearances","starts","accepted_events","activity_per100"))

def validate_rows(rows):
    if type(rows) is not list or not 0 < len(rows) <= 100000:
        raise ValueError("Functional population")
    seen, result = set(), []
    for row in rows:
        if type(row) is not dict or set(row) != FIELDS:
            raise ValueError("Functional row schema")
        if (row["schema"],row["source"],row["season"]) != (SCHEMA,"wyscout","2017/18"):
            raise ValueError("Functional version")
        if any(type(row[k]) is not int or row[k] <= 0 for k in IDENTITY[2:]):
            raise ValueError("Functional identity")
        key = tuple(row[k] for k in IDENTITY)
        if key in seen:
            raise ValueError("Duplicate functional identity")
        seen.add(key)
        if row["competition_id"] not in LEAGUES or row["league_name"] != LEAGUES[row["competition_id"]]:
            raise ValueError("Competition mapping")
        if any(type(row[k]) is not str or not row[k].strip() for k in ("player_name","team_name")):
            raise ValueError("Functional label")
        if row["position_group"] not in (None,"GK","DF","MD","FW"):
            raise ValueError("Position")
        if any(row[k] is not None for k in ("minutes","appearances","starts")):
            raise ValueError("Temporal exposure must be null")
        n = row["accepted_events"]
        if type(n) is not int or n <= 0:
            raise ValueError("Event denominator")
        if any(type(row[k]) is not int or not 0 <= row[k] <= n for k in ACTIVITY):
            raise ValueError("Event counts")
        if not row["goals"] <= row["shots_on_target"] <= row["shots"]:
            raise ValueError("Shot subsets")
        groups = metric_groups(row)
        def same(value, expected):
            if expected is None:
                return value is None
            return type(value) in (int,float) and math.isfinite(value) and math.isclose(value,expected,rel_tol=1e-12,abs_tol=1e-12)
        if any(not same(row[k],v) for k,v in groups["efficiency"].items()):
            raise ValueError("Efficiency reconciliation")
        rates = row["activity_per100"]
        if type(rates) is not dict or set(rates) != set(ACTIVITY) or any(not same(rates[k],100*row[k]/n) for k in ACTIVITY):
            raise ValueError("Activity reconciliation")
        result.append(dict(row, activity_per100=dict(rates)))
    return result
