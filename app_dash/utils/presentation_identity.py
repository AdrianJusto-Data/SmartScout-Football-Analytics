"""Conservative UI guard, not a canonical identity contract."""

def safe_reference(frame, name):
    from utils.similitud import normalizar_nombre
    if not isinstance(name, str) or not normalizar_nombre(name):
        return False
    matches = frame.loc[frame['Player'].map(normalizar_nombre).eq(normalizar_nombre(name))]
    # Until SS-200 integration, multiple snapshots cannot prove identity.
    return len(matches) == 1 and matches.iloc[0]['Player'] == name


def canonical_record_id(row):
    import hashlib
    import json
    key = [row[k] for k in ('source', 'season', 'competition_id', 'team_id', 'player_id')]
    if any(type(v) is not int or v <= 0 for v in key[2:]):
        raise ValueError('Invalid canonical ID')
    return hashlib.sha256(json.dumps(key, separators=(',', ':')).encode()).hexdigest()
