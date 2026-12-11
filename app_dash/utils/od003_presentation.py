"""OD003 presentation helpers; no dataset activation or model changes."""
ACTIVITY = ("goals","assists","shots","shots_on_target","passes","accurate_passes",
            "crosses","interceptions","fouls","yellow_cards","red_cards")
RATIOS = {"shot_accuracy": ("shots_on_target","shots"),
          "conversion": ("goals","shots"),
          "pass_accuracy": ("accurate_passes","passes")}

def count(row, key):
    value = row.get(key)
    if value is not None and (type(value) is not int or value < 0):
        raise ValueError("Invalid metric: " + key)
    return value

def metric_groups(row, *, minutes_validated=False):
    """Caller must establish minutes authority from accepted dataset metadata."""
    if type(minutes_validated) is not bool:
        raise ValueError("Explicit minutes authority required")
    activity = {key: count(row,key) for key in ACTIVITY}
    efficiency = {}
    for key,(a,b) in RATIOS.items():
        numerator, denominator = activity[a], activity[b]
        if numerator is not None and denominator is not None and numerator > denominator:
            raise ValueError("Subset invariant: " + key)
        efficiency[key] = numerator / denominator if numerator is not None and denominator else None
    minutes = count(row,"minutes") if minutes_validated else None
    per90 = {key: 90*value/minutes if minutes and value is not None else None
             for key,value in activity.items()}
    return {"activity":activity,"efficiency":efficiency,"per90":per90,
            "minutes":minutes,"per90_available":bool(minutes)}
