"""Preflight only. Final public envelope contract and acceptance still required."""
import hashlib
import json
import math
import re
from utils.real_presentation import FIELDS, KEY, METRICS, validate_rows

def preflight(payload, expected_sha256, expected_manifest_digest, attribution):
    if type(payload) is not bytes or not 0 < len(payload) <= 32_000_000:
        raise ValueError("Invalid aggregate payload size")
    if type(expected_sha256) is not str or not re.fullmatch(r"[0-9a-f]{64}", expected_sha256):
        raise ValueError("Independent digest required")
    if hashlib.sha256(payload).hexdigest() != expected_sha256:
        raise ValueError("Aggregate digest mismatch")
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate JSON key")
            result[key] = value
        return result
    def reject(value):
        raise ValueError("Invalid JSON constant")
    envelope = json.loads(payload, object_pairs_hook=unique, parse_constant=reject)
    if type(envelope) is not dict or envelope.get("schema") != "SSDS-WY-PUBLIC-1":
        raise ValueError("Unexpected public schema")
    if set(envelope) != {"schema", "manifest_digest", "diagnostics", "rows"}:
        raise ValueError("Unexpected envelope fields")
    if type(expected_manifest_digest) is not str or not re.fullmatch(r"[0-9a-f]{64}", expected_manifest_digest) or envelope["manifest_digest"] != expected_manifest_digest:
        raise ValueError("Untrusted manifest")
    if type(attribution) is not dict or attribution.get("manifest_digest") != expected_manifest_digest or attribution.get("output_sha256") != expected_sha256:
        raise ValueError("Attribution digest mismatch")
    diagnostics = envelope.get("diagnostics")
    counts = ("input_events", "accepted_events", "excluded_events", "shootout_events")
    if type(diagnostics) is not dict or set(diagnostics) != set(counts + ("policy", "coverage", "materiality_status")):
        raise ValueError("Unexpected diagnostics fields")
    if diagnostics["policy"] != "SS-PC-REBASELINE-001:7626184502" or diagnostics["materiality_status"] != "PENDING_INDEPENDENT_REVIEW":
        raise ValueError("Unexpected diagnostic policy")
    if any(type(diagnostics[k]) is not int or diagnostics[k] < 0 for k in counts):
        raise ValueError("Invalid diagnostic counts")
    if sum(diagnostics[k] for k in counts[1:]) != diagnostics["input_events"]:
        raise ValueError("Diagnostic reconciliation failed")
    coverage = diagnostics["coverage"]
    if type(coverage) not in (int, float) or not 0 <= coverage <= 1 or not math.isfinite(coverage):
        raise ValueError("Invalid coverage")
    quality = attribution.get("aggregate_quality")
    keys = ("usable_non_p_matches", "input_non_p_matches", "fully_quarantined_matches", "accepted_events", "shootout_events")
    if type(quality) is not dict or any(type(quality.get(k)) is not int or quality[k] < 0 for k in keys):
        raise ValueError("Invalid attribution quality counts")
    if quality["input_non_p_matches"] <= 0 or quality["usable_non_p_matches"] + quality["fully_quarantined_matches"] != quality["input_non_p_matches"]:
        raise ValueError("Invalid coverage denominator")
    if coverage != quality["usable_non_p_matches"] / quality["input_non_p_matches"] or any(quality[k] != diagnostics[k] for k in ("accepted_events", "shootout_events")):
        raise ValueError("Attribution reconciliation failed")
    rows = envelope.get("rows")
    if type(rows) is not list or not 0 < len(rows) <= 100_000:
        raise ValueError("Invalid rows")
    for row in rows:
        if type(row) is not dict or set(row) != FIELDS:
            raise ValueError("Unexpected row fields")
        if any(type(row[k]) is not int or row[k] <= 0 for k in KEY[2:]):
            raise ValueError("Invalid identity")
        if any(type(row[k]) is not int or row[k] < 0 for k in METRICS):
            raise ValueError("Invalid metric")
        if row["position_group"] not in (None, "GK", "DF", "MD", "FW"):
            raise ValueError("Invalid position")
        if row["starts"] > row["appearances"] or row["minutes"] > 90 * row["appearances"]:
            raise ValueError("Invalid participation")
        if row["goals"] > row["shots_on_target"] or row["shots_on_target"] > row["shots"] or row["accurate_passes"] > row["passes"] or row["crosses"] > row["passes"]:
            raise ValueError("Invalid metric subset")
    validated = validate_rows(rows)
    # No row exposure or activation until final envelope/attribution contract accepted.
    return {"schema": "SSDS-WY-PUBLIC-1", "row_count": len(validated),
            "sha256": expected_sha256, "activation": "HOLD"}
