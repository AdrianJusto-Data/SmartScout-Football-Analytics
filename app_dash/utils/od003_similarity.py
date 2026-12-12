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

def synthetic_od003_rows():
    """Invented event-count profiles; no external dataset or real identities."""
    import os
    from utils.presentation_identity import canonical_record_id
    if not (os.environ.get("SMARTSCOUT_SYNTHETIC_DEMO")=="1" and os.environ.get("SMARTSCOUT_DASH_NEXT")=="1"):
        raise RuntimeError("Synthetic OD003 demonstration requires Scouting V2")
    rows=[]
    # Competition identifiers are internal cohort selectors for the unchanged ranking
    # engine. Names, identities, seasons and all counts are fictional.
    for family_i,family in enumerate(("DF","MD","FW")):
        for j in range(20):
            i=family_i*20+j+1
            shots=12+(j*7+family_i*5)%42
            on_target=3+(j*3+family_i)%(shots-2)
            passes=180+(i*37)%530
            comp=(524,412,426,364,795)[j%5]
            row=dict(source="synthetic-od003",season="DEMO",competition_id=comp,team_id=901+j%6,
                     player_id=9001+i,player_name=f"Perfil ficticio {family}-{j+1:02}",
                     team_name=f"Club ficticio {j%6+1}",position_group=family,
                     league_name=f"Liga ficticia {j%5+1}",accepted_events=1000+i*11,
                     goals=(i*3)%(on_target+1),assists=(i*7)%15,shots=shots,shots_on_target=on_target,
                     passes=passes,accurate_passes=int(passes*(.63+(j%26)/100)),
                     crosses=(i*7)%44,interceptions=(i*11)%87,fouls=(i*5)%32,
                     yellow_cards=i%8,red_cards=i%2)
            rows.append(dict(row,record_id=canonical_record_id(row)))
    return rows

def rank_synthetic_records(rows, record_id, model, weights=None):
    """Run the accepted numerical engine on a strictly fictional cohort."""
    import os
    if not (os.environ.get("SMARTSCOUT_SYNTHETIC_DEMO")=="1" and os.environ.get("SMARTSCOUT_DASH_NEXT")=="1"):
        raise RuntimeError("Synthetic OD003 demonstration requires Scouting V2")
    if not rows or any(r.get("source")!="synthetic-od003" or r.get("season")!="DEMO" for r in rows):
        raise ValueError("Synthetic records only")
    lookup={tuple(r[k] for k in KEY):r for r in rows}
    prepared=prepare(rows)
    reference=next((k for k,r in lookup.items() if r["record_id"]==record_id),None)
    if reference is None or not any(k==reference for k,_,_ in prepared):
        raise ValueError("Reference not eligible")
    return [(lookup[k],score) for k,score in rank(prepared,reference,model,weights)]
