"""Contratos independientes del pipeline legado; datos sintéticos o autorizados."""
from collections import defaultdict
from datetime import date
from math import isfinite

def annual(rows):
    seen=set()
    groups=defaultdict(lambda: {"minutes":0,"goals":0,"teams":[]})
    for r in rows:
        key=tuple(r[k] for k in ("player_id","season","team_id"))
        if any(v is None or v=="" for v in key) or key in seen:
            raise ValueError("invalid or duplicate key")
        seen.add(key)
        if not isinstance(key[1],int) or isinstance(key[1],bool):
            raise ValueError("season must be start year")
        if r.get("nonoverlap_verified") is not True:
            raise ValueError("non-overlap evidence required")
        for k in ("minutes","goals"):
            v=r[k]
            if isinstance(v,bool) or not isinstance(v,(int,float)) or not isfinite(v) or v<0:
                raise ValueError("invalid metric")
        if r["minutes"]==0 and r["goals"]>0:
            raise ValueError("goals without minutes")
        g=groups[key[:2]]
        g["minutes"]+=r["minutes"]
        g["goals"]+=r["goals"]
        g["teams"].append(key[2])
    out=[]
    for (p,s),g in groups.items():
        out.append(dict(player_id=p,season=s,**g,goals90=90*g["goals"]/g["minutes"] if g["minutes"] else None))
    return out

def longitudinal(rows):
    index={}
    for r in rows:
        k=(r["player_id"],r["season"])
        if k in index: raise ValueError("duplicate annual key")
        index[k]=r
    out=[]
    for (p,s),r in index.items():
        prev=index.get((p,s-1))
        out.append(dict(r,has_history=prev is not None,delta_minutes=r["minutes"]-prev["minutes"] if prev is not None else None))
    return out

def valuation_asof(rows,player_id,cutoff,max_age_days):
    if max_age_days<0: raise ValueError("invalid age")
    eligible=[]
    seen=set()
    for r in rows:
        if r["player_id"]!=player_id: continue
        d=date.fromisoformat(r["date"])
        a=date.fromisoformat(r["available_date"])
        if d in seen: raise ValueError("duplicate valuation date")
        seen.add(d)
        v=r["value"]
        if not isinstance(v,(int,float)) or isinstance(v,bool) or not isfinite(v) or v<0 or a<d:
            raise ValueError("invalid valuation")
        if d<=cutoff and a<=cutoff and (cutoff-d).days<=max_age_days:
            eligible.append((d,r))
    return max(eligible,key=lambda x:x[0])[1].copy() if eligible else None
