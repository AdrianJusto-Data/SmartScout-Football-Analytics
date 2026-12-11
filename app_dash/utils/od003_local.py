"""Local OD003 reader; caller supplies independently accepted payload digest."""
import hashlib
import hmac
import json
import re
from pathlib import Path
from utils.od003_consumer import validate_rows

MAX_BYTES = 32_000_000

def load_rows(path, expected_sha256):
    if not isinstance(expected_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_sha256):
        raise ValueError("Trusted payload digest required")
    with Path(path).open("rb") as stream:
        payload = stream.read(MAX_BYTES + 1)
    if not 0 < len(payload) <= MAX_BYTES:
        raise ValueError("Payload size")
    if not hmac.compare_digest(hashlib.sha256(payload).hexdigest(), expected_sha256):
        raise ValueError("Payload digest mismatch")
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("Duplicate JSON key")
            result[key] = value
        return result
    def reject(value):
        raise ValueError("Invalid JSON constant")
    document = json.loads(payload, object_pairs_hook=pairs, parse_constant=reject)
    if type(document) is dict:
        if set(document) != {"schema", "manifest_digest", "diagnostics", "rows"} or document["schema"] != "SSDS-WY-FUNCTIONAL-1":
            raise ValueError("OD003 envelope schema")
        if not isinstance(document["manifest_digest"], str) or not re.fullmatch(r"[0-9a-f]{64}", document["manifest_digest"]):
            raise ValueError("OD003 manifest digest")
        if type(document["diagnostics"]) is not dict:
            raise ValueError("OD003 diagnostics")
        document = document["rows"]
    return validate_rows(document)
