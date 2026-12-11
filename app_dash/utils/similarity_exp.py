"""Candidate SS-SIM-EXP-1; no physical availability or M1 replacement claim."""
import math
from collections import Counter

VERSION = "SS-SIM-EXP-1"
KEY = ("source","season","competition_id","team_id","player_id")
M1 = ("goals","assists","shots","shots_on_target","passes","accurate_passes","crosses","interceptions","fouls")
PER90 = M1 + ("cards",)
RATES = ("shot_accuracy","conversion","pass_accuracy")
FEATURES = tuple(k+"_per90" for k in PER90)+RATES

def features(row):
    """Nominal minutes; cards count yellow and red sanctions separately."""
    counts = {k:row[k] for k in M1+("yellow_cards","red_cards","minutes")}
    if any(type(v) is not int or v<0 for v in counts.values()):
        raise ValueError("count schema")
    if not counts["goals"]<=counts["shots_on_target"]<=counts["shots"] or counts["accurate_passes"]>counts["passes"] or counts["crosses"]>counts["passes"]:
        raise ValueError("subset invariant")
    counts["cards"]=counts["yellow_cards"]+counts["red_cards"]
    def ratio(a,b,scale=1):
        return scale*counts[a]/counts[b] if counts[b]>0 else None
    return {**{k+"_per90":ratio(k,"minutes",90) for k in PER90},
            "shot_accuracy":ratio("shots_on_target","shots"),
            "conversion":ratio("goals","shots"),
            "pass_accuracy":ratio("accurate_passes","passes")}

def rank(rows, reference, *, model="M2", mode="positional", selected=FEATURES, weights=None, min_minutes=450, top_k=None):
    """Complete-case cohort, log1p/max fitted within cohort; no implicit fallback."""
    if model not in ("M2","M3","M4") or mode not in ("global","positional","configurable"):
        raise ValueError("model/mode")
    if type(min_minutes) is not int or min_minutes<=0 or (top_k is not None and (type(top_k) is not int or top_k<=0)):
        raise ValueError("eligibility")
    selected=tuple(selected)
    if len(set(selected))!=len(selected) or not set(selected)<=set(FEATURES) or len(selected)<3:
        raise ValueError("feature selection")
    if model=="M2" and weights is not None:
        raise ValueError("M2 unweighted")
    if model=="M3" and (mode!="positional" or weights is None):
        raise ValueError("M3 explicit positional weights")
    weights=dict.fromkeys(selected,1.) if weights is None else weights
    if set(weights)!=set(selected) or any(type(v) not in (int,float) or not math.isfinite(v) or v<0 for v in weights.values()) or not any(weights.values()):
        raise ValueError("weights")
    effective={k:weights[k]/max(weights.values()) for k in selected}
    if type(reference) is not tuple or len(reference)!=len(KEY) or reference[:2]!=("wyscout","2017/18") or any(type(v) is not int or v<=0 for v in reference[2:]):
        raise ValueError("reference key")
    keyed={}
    prepared={}
    attrition={}
    for row in rows:
        key=tuple(row[k] for k in KEY)
        if key[:2]!=("wyscout","2017/18") or any(type(v) is not int or v<=0 for v in key[2:]):
            raise ValueError("canonical key")
        if row["position_group"] not in (None,"GK","DF","MD","FW"):
            raise ValueError("canonical role")
        prepared[key]=features(row)
        if key in keyed:
            raise ValueError("duplicate key")
        keyed[key]=row
    ref=keyed.get(reference)
    if ref is None:
        raise ValueError("reference")
    cohort={}
    missing=0
    for key,row in keyed.items():
        if row["season"]!=ref["season"] or row["position_group"] is None or row["minutes"]<min_minutes:
            continue
        if mode=="positional" and row["position_group"]!=ref["position_group"]:
            continue
        role=row["position_group"]
        stats=attrition.setdefault(role,Counter())
        stats["eligible_m1"]+=1
        f=prepared[key]
        if any(f[k] is None for k in selected if effective[k]>0):
            stats["missing_excluded"]+=1
            missing+=1
            continue
        stats["eligible_m2"]+=1
        cohort[key]=f
    if reference not in cohort:
        return dict(version=VERSION,model=model,mode=mode,results=[],active_features=[],cohort=len(cohort),missing_excluded=missing,attrition_by_role={k:dict(v) for k,v in attrition.items()},cohort_scope="same_position" if mode=="positional" else "global_same_season",status="REFERENCE_INELIGIBLE")
    maxima={k:max(math.log1p(f[k]) for f in cohort.values()) for k in selected if effective[k]>0}
    active=[k for k in selected if maxima.get(k,0)>0 and effective[k]>0]
    def vector(f):
        return [math.sqrt(effective[k])*math.log1p(f[k])/maxima[k] for k in active]
    a=vector(cohort[reference])
    norm=math.hypot(*a)
    results=[]
    if len(active)>=3 and norm:
        for key,f in cohort.items():
            if key==reference:
                continue
            b=vector(f)
            bn=math.hypot(*b)
            if bn:
                score=math.fsum((x/norm)*(y/bn) for x,y in zip(a,b))
                results.append((key,min(1.,max(0.,score))))
    results.sort(key=lambda x:(-x[1],x[0]))
    return dict(version=VERSION,model=model,mode=mode,results=results if top_k is None else results[:top_k],active_features=active,cohort=len(cohort),missing_excluded=missing,attrition_by_role={k:dict(v) for k,v in attrition.items()},cohort_scope="same_position" if mode=="positional" else "global_same_season",status="OK" if results else "INSUFFICIENT_SIGNAL")
