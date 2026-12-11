"""Independent fictional cohort for CP113 preview; never reads real data."""
import os
from utils.similarity_exp import FEATURES, KEY, rank

def preview_rows():
    if os.environ.get("SMARTSCOUT_SYNTHETIC_DEMO")!="1" or os.environ.get("SMARTSCOUT_INDEPENDENT_MVP")!="1":
        raise RuntimeError("Synthetic preview only")
    rows=[]
    for i in range(1,11):
        role=("DF","MD","FW")[(i-1)%3] if i<10 else "GK"
        rows.append(dict(source="wyscout",season="2017/18",competition_id=1,team_id=i,player_id=i,
            player_name=f"Perfil ficticio {i}",position_group=role,minutes=600+30*i,
            goals=i,assists=2+i%4,shots=20+i,shots_on_target=10+i,passes=100+7*i,
            accurate_passes=80+5*i,crosses=3+i%5,interceptions=2+i%7,fouls=1+i%3,
            yellow_cards=i%3,red_cards=i%2))
    return rows

def calculate(model, reference, weights):
    rows=[r for r in preview_rows() if r["position_group"]!="GK"]
    ref=next((r for r in rows if str(r["player_id"])==reference),None)
    if ref is None or model not in ("M2","M3","M4"):
        raise ValueError("Reference/model")
    key=tuple(ref[k] for k in KEY)
    if model=="M2":
        return rank(rows,key,model=model,mode="global",top_k=10)
    if model=="M3":
        return rank(rows,key,model=model,mode="positional",weights=dict.fromkeys(FEATURES,1),top_k=10)
    if len(weights)!=len(FEATURES) or any(type(w) not in (int,float) or not 0<=w<=100 for w in weights) or sum(w>0 for w in weights)<3:
        raise ValueError("Weights")
    return rank(rows,key,model=model,mode="configurable",weights=dict(zip(FEATURES,weights)),top_k=10)
