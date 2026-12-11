"""Explicit reviewed crosswalk; never infer identity from names."""
def build_crosswalk(rows):
    index={}
    reverse={}
    for row in rows:
        source,external,canonical=(row[k] for k in ("source","external_id","player_id"))
        if any(not isinstance(v,str) or not v.strip() for v in (source,external,canonical)):
            raise ValueError("invalid identity")
        if row.get("reviewed") is not True or not row.get("evidence"):
            raise ValueError("unreviewed mapping")
        key=(source,external)
        rev=(source,canonical)
        if key in index or rev in reverse:
            raise ValueError("ambiguous or duplicate mapping")
        index[key]=canonical
        reverse[rev]=external
    return index
