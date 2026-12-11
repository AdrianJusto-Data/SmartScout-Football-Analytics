"""Read-only legacy taxonomy crosswalk; synthetic identities only."""
from math import isfinite
from statistics import mean

SOURCE_BLOB = "71442f43586a650c109ecc5cf0b7dc997a92e36b"
FEATURES = ["Gls90_pct","Ast90_pct","Shots90_pct","SoT90_pct","SCA90_pct","GCA90_pct","Int90_pct","TklW90_pct","Fls90_pct","Fld90_pct","CrdY90_pct","CrdR90_pct","ShotAccuracy_pct","GoalEfficiency_pct","Crs90_pct","Off90_pct"]
ROLES = {
    "Central_Defensivo": {
        "family": "DF_Central",
        "reference_names": [
            "Antonio Rüdiger",
            "Kalidou Koulibaly",
            "William Saliba"
        ]
    },
    "Central_Completo": {
        "family": "DF_Central",
        "reference_names": [
            "Virgil van Dijk",
            "Rúben Dias",
            "Alessandro Bastoni"
        ]
    },
    "Central_Salida": {
        "family": "DF_Central",
        "reference_names": [
            "David Alaba",
            "Marquinhos",
            "Jules Koundé"
        ]
    },
    "Lateral_Ofensivo": {
        "family": "DF_Lateral",
        "reference_names": [
            "Trent Alexander-Arnold",
            "Andy Robertson",
            "Theo Hernández"
        ]
    },
    "Lateral_Defensivo": {
        "family": "DF_Lateral",
        "reference_names": [
            "Kyle Walker",
            "Aaron Wan-Bissaka",
            "Giovanni Di Lorenzo"
        ]
    },
    "Carrilero": {
        "family": "DF_Lateral",
        "reference_names": [
            "Achraf Hakimi",
            "Federico Dimarco",
            "Jeremie Frimpong"
        ]
    },
    "Pivote_Defensivo": {
        "family": "MF_Defensivo",
        "reference_names": [
            "Casemiro",
            "Aurélien Tchouaméni",
            "Manuel Ugarte"
        ]
    },
    "Pivote_Moderno": {
        "family": "MF_Defensivo",
        "reference_names": [
            "Rodri",
            "Joshua Kimmich",
            "Declan Rice"
        ]
    },
    "Interior_Creativo": {
        "family": "MF_Ofensivo",
        "reference_names": [
            "Kevin De Bruyne",
            "Martin Ødegaard",
            "Bruno Fernandes"
        ]
    },
    "Mediapunta": {
        "family": "MF_Ofensivo",
        "reference_names": [
            "Jude Bellingham",
            "Phil Foden",
            "Florian Wirtz"
        ]
    },
    "Box_to_Box": {
        "family": "MF_Ofensivo",
        "reference_names": [
            "Federico Valverde",
            "Nicolò Barella",
            "Leon Goretzka"
        ]
    },
    "Extremo_Goleador": {
        "family": "FW_Banda",
        "reference_names": [
            "Mohamed Salah",
            "Son Heung-min",
            "Leroy Sané"
        ]
    },
    "Extremo_Clasico": {
        "family": "FW_Banda",
        "reference_names": [
            "Jeremy Doku",
            "Rafael Leão",
            "Kingsley Coman"
        ]
    },
    "Extremo_Invertido": {
        "family": "FW_Banda",
        "reference_names": [
            "Bukayo Saka",
            "Vinícius Júnior",
            "Riyad Mahrez"
        ]
    },
    "Ariete": {
        "family": "FW_Centro",
        "reference_names": [
            "Robert Lewandowski",
            "Ciro Immobile",
            "Victor Osimhen"
        ]
    },
    "Delantero_Total": {
        "family": "FW_Centro",
        "reference_names": [
            "Erling Haaland",
            "Harry Kane",
            "Karim Benzema"
        ]
    },
    "Segundo_Delantero": {
        "family": "FW_Centro",
        "reference_names": [
            "Antoine Griezmann",
            "Paulo Dybala",
            "Roberto Firmino"
        ]
    }
}

def reference_centroid(role, rows, reference_ids):
    if role not in ROLES or len(reference_ids)!=3 or len(set(reference_ids))!=3:
        raise ValueError("invalid reference contract")
    groups = {p: [] for p in reference_ids}
    seen = set()
    for r in rows:
        p = r["player_id"]
        if p not in groups or r["family"] != ROLES[role]["family"]:
            raise ValueError("reference identity or family mismatch")
        key = (p,r["season"])
        if key in seen:
            raise ValueError("duplicate reference season")
        seen.add(key)
        if any(not isfinite(r[f]) or not 0 <= r[f] <= 100 for f in FEATURES):
            raise ValueError("invalid feature")
        groups[p].append(r)
    if not all(groups.values()):
        raise ValueError("missing reference")
    return {f:mean(mean(r[f] for r in g) for g in groups.values()) for f in FEATURES}

DIMENSIONS = ("fit","performance","potential","opportunity","confidence")

def composite(values, weights):
    if set(weights)!=set(DIMENSIONS) or set(values)!=set(DIMENSIONS):
        raise ValueError("schema mismatch")
    if any(not isfinite(w) or w<0 for w in weights.values()) or abs(sum(weights.values())-1)>1e-9:
        raise ValueError("invalid weights")
    if any(v is not None and (not isfinite(v) or not 0<=v<=1) for v in values.values()):
        raise ValueError("invalid input")
    missing = [k for k in DIMENSIONS if values[k] is None]
    coverage = sum(weights[k] for k in DIMENSIONS if values[k] is not None)
    contributions = {k:weights[k]*values[k] if values[k] is not None else None for k in DIMENSIONS}
    return {"score":sum(v for v in contributions.values() if v is not None) if coverage>=1-1e-9 else None,
            "coverage":coverage,"missing":missing,"contributions":contributions,"weights":dict(weights),"inputs":dict(values)}

def synthetic_reference_registry(role):
    return {f"SYN-{role}-{i+1}": name for i,name in enumerate(ROLES[role]["reference_names"])}

def anchored_centroid(role, rows):
    registry = synthetic_reference_registry(role)
    rows = list(rows)
    for r in rows:
        if r["player_id"] not in registry or r.get("reference_name") != registry[r["player_id"]]:
            raise ValueError("unanchored reference slot")
    return reference_centroid(role, rows, list(registry))

def multidimensional_rank(rows, weights, budget, role):
    if role not in ROLES or not isfinite(budget) or budget < 0:
        raise ValueError("invalid ranking contract")
    composite(dict.fromkeys(DIMENSIONS,0),weights)
    eligible, excluded, seen = [], [], set()
    for r in rows:
        p = r["player_id"]
        if not isinstance(p,str) or not p.startswith("SYN-") or p in seen:
            raise ValueError("invalid or duplicate synthetic identity")
        seen.add(p)
        value = r.get("value_eur")
        reason = None
        if r.get("family") != ROLES[role]["family"]:
            reason = "family_mismatch"
        elif value is None or not isfinite(value) or value < 0:
            reason = "missing_or_invalid_value"
        elif value > budget:
            reason = "over_budget"
        else:
            result = composite(r["dimensions"],weights)
            if result["score"] is None:
                reason = "missing_weighted_dimension"
        if reason:
            excluded.append({"player_id":p,"reason":reason})
        else:
            eligible.append(dict(result,player_id=p,value_eur=value,role=role))
    return sorted(eligible,key=lambda r:(-r["score"],r["value_eur"],r["player_id"])),excluded
