"""Reproduce the existing public, fictional OD003 model study; never read real data."""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import logging
import math
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "models" / "registry.json"
MODEL_PATH = "smartscout_data/independent/od003_rank.py"
FIXTURE_PATH = "app_dash/utils/od003_similarity.py"
RUNS = (
    ("M2", "M2", None),
    ("M3", "M3", None),
    ("M4-uniforme", "M4", [1] * 13),
    ("M4-ponderado", "M4", [18] + [1] * 12),
)
MIN_CANDIDATES = 10
sys.path[:0] = [str(ROOT), str(ROOT / "app_dash")]


class RankingQualityError(ValueError):
    def __init__(self, event):
        super().__init__(event["message"])
        self.event = event


def digest(path: Path) -> str:
    # Git for Windows may materialize tracked text with CRLF. Hash canonical
    # UTF-8 source bytes, allowing only that line-ending equivalence.
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def load_registered_engine():
    """Load the versioned code artifact only after matching its registered hash."""
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    artifact = registry["artifacts"]["OD003"]
    if artifact["path"] != MODEL_PATH or artifact["sha256"] != digest(ROOT / MODEL_PATH):
        raise ValueError("Registered model artifact mismatch")
    fixture = registry["fixture"]
    if fixture["path"] != FIXTURE_PATH or fixture["sha256"] != digest(ROOT / FIXTURE_PATH):
        raise ValueError("Registered fixture mismatch")
    return registry, importlib.import_module("smartscout_data.independent.od003_rank")


def fixture_rows():
    # Same explicit synthetic mode and fixture that the Dash laboratory uses.
    from unittest.mock import patch

    with patch.dict("os.environ", {"SMARTSCOUT_SYNTHETIC_DEMO": "1", "SMARTSCOUT_DASH_NEXT": "1"}):
        from utils.od003_similarity import synthetic_od003_rows

        return synthetic_od003_rows()


def log_event(level: str, event: str, message: str, **fields) -> dict[str, Any]:
    return {"level": level, "event": event, "message": message, **fields}


def quality_event(scenario: str, reference: str, count: int) -> dict[str, Any]:
    valid = count >= MIN_CANDIDATES
    return log_event(
        "INFO" if valid else "ERROR",
        "inference" if valid else "quality_alert",
        "Ranking computed" if valid else "Insufficient demo candidates",
        scenario=scenario,
        reference=reference,
        candidates=count,
        threshold=MIN_CANDIDATES,
    )


def summarize_logs(events: list[dict[str, Any]]) -> dict[str, Any]:
    inference = [event for event in events if event["event"] in ("inference", "quality_alert")]
    return {
        "inferences": len(inference),
        "candidates_total": sum(event["candidates"] for event in inference),
        "mean_candidates": round(sum(event["candidates"] for event in inference) / len(inference), 4) if inference else 0,
        "quality_alerts": sum(event["level"] == "ERROR" for event in inference),
    }


def overlap(first, second):
    return len({key for key, _ in first} & {key for key, _ in second}) / len(first)


def evaluate() -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Run all 24 holdout queries using the unchanged registered M2–M4 engine."""
    registry, engine = load_registered_engine()
    rows = fixture_rows()
    if len(rows) != 60 or any(r["source"] != "synthetic-od003" or r["season"] != "DEMO" for r in rows):
        raise ValueError("Expected the original fictional fixture only")
    prepared = engine.prepare(rows)
    if len(prepared) != 60:
        raise ValueError("Unexpected prepared cohort")
    reports = {}
    events = []
    fit_count = sum(key[2] in engine.TRAIN for key, _, _ in prepared)
    for role in ("DF", "MD", "FW"):
        queries = [(key, vector) for key, family, vector in prepared
                   if family == role and key[2] not in engine.TRAIN]
        comparisons = []
        for key, _ in queries:
            result = []
            for scenario, model, weights in RUNS:
                begin = time.monotonic()
                ranking = engine.rank(prepared, key, model, weights)
                event = quality_event(scenario, str(key[-1]), len(ranking))
                event["duration_ms"] = round((time.monotonic() - begin) * 1000, 3)
                events.append(event)
                if event["level"] == "ERROR":
                    raise RankingQualityError(event)
                if not all(math.isfinite(score) and 0 <= score <= 1 for _, score in ranking):
                    raise ValueError("Invalid cosine score")
                if any(candidate[2] not in engine.TRAIN or candidate[-1] == key[-1] for candidate, _ in ranking):
                    raise ValueError("Ranking candidate outside training cohort")
                result.append(ranking)
            comparisons.append([overlap(result[0], result[1]), overlap(result[1], result[2]),
                                overlap(result[2], result[3])])
        reports[role] = {
            "queries": len(queries),
            "overlap_m2_m3": round(sum(x[0] for x in comparisons) / len(comparisons), 4),
            "overlap_m3_m4_uniform": round(sum(x[1] for x in comparisons) / len(comparisons), 4),
            "overlap_m4_weight_effect": round(sum(x[2] for x in comparisons) / len(comparisons), 4),
        }
    # Existing M8 fit/predict smoke, using exactly the public fictional example.
    m8 = registry["artifacts"]["M8"]
    if m8["path"] != "smartscout_data/science/archetypes_m8.py" or m8["sha256"] != digest(ROOT / m8["path"]):
        raise ValueError("Registered M8 artifact mismatch")
    from smartscout_data.science.archetypes_m8 import assign, fit_archetypes

    train = [[base + j * 0.01 for j in range(13)] for base in (0.1, 0.12, 0.8, 0.82)]
    examples = [[base + j * 0.01 for j in range(13)] for base in (0.11, 0.81, 0.15)]
    labels = assign(fit_archetypes(train, k=2), examples)
    m8_ok = bool(labels[0] == labels[2] and labels[0] != labels[1])
    if not m8_ok:
        raise ValueError("M8 fit/predict smoke failed")
    report = {
        "scope": "synthetic-only",
        "registry_version": registry["registry_version"],
        "artifact_sha256": registry["artifacts"]["OD003"]["sha256"],
        "fixture_sha256": registry["fixture"]["sha256"],
        "profiles": len(prepared),
        "training_profiles": fit_count,
        "holdout_profiles": len(prepared) - fit_count,
        "feature_count": len(engine.FEATURES),
        "metrics": reports,
        "log_metrics": summarize_logs(events),
        "m8_fit_predict_smoke": m8_ok,
    }
    return report, events


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "runs" / "demo")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    log = logging.getLogger("smartscout-evidence")
    log.setLevel(logging.ERROR)
    try:
        report, events = evaluate()
    except (ValueError, KeyError, OSError) as exc:
        error = exc.event if isinstance(exc, RankingQualityError) else log_event("ERROR", "evaluation_failed", str(exc))
        (args.out / "report.json").unlink(missing_ok=True)
        (args.out / "inference.jsonl").write_text(json.dumps(error) + "\n", encoding="utf-8")
        log.error("Evaluation failed: %s", exc)
        return 1
    (args.out / "inference.jsonl").write_text(
        "".join(json.dumps(event, sort_keys=True) + "\n" for event in events), encoding="utf-8")
    (args.out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
