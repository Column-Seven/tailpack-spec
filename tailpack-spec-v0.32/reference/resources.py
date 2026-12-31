"""Offline v0.31 resource checks. No downloader, resolver, or loader."""
import hashlib
import re
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit, unquote

SCHEMES = {"https":"https", "ipfs":"ipfs", "arweave":"ar", "bsv":"bsv",
           "s3":"s3", "gcs":"gs", "video_shards":"https"}


def check_sources(sources):
    errors, seen = [], set()
    for item in sources:
        raw, kind = item["uri"], item["type"]
        if (kind, raw) in seen:
            errors.append("Duplicate resource source")
        seen.add((kind, raw))
        try:
            u = urlsplit(raw)
            # Do not treat URI parsing as authorization or network safety.
            if (u.scheme != SCHEMES[kind] or not u.hostname or
                    u.username is not None or u.password is not None or
                    "?" in raw or "#" in raw or "%" in u.netloc or
                    any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in raw) or
                    any(c in unquote(raw) for c in ("\\", "\x00", "\r", "\n"))):
                errors.append("Invalid or credential-bearing resource locator")
            _ = u.port
            if kind not in ("https", "video_shards") and u.port is not None:
                errors.append("Unexpected port in resource locator")
        except (ValueError, KeyError):
            errors.append("Invalid resource locator")
    return errors


def check_resources(resources):
    errors, ids = [], set()
    for r in resources:
        if r["id"] in ids:
            errors.append("Duplicate resource ID: " + r["id"])
        ids.add(r["id"])
        errors += check_sources(r["sources"])
    return errors


def check_model_refs(env, local_resources, pack_resources):
    errors = []
    local = {r["id"] for r in local_resources}
    shared = {r["id"] for r in pack_resources} if pack_resources is not None else None
    lists = [env.get("preferred_models", [])]
    lists += [p.get("preferred_models", []) for p in env.get("execution_profiles", {}).values()]
    for models in lists:
        for model in models:
            for r in model.get("resource_refs", []):
                if r["scope"] == "pack":
                    if shared is None:
                        errors.append("Pack context required for resource: " + r["id"])
                    elif r["id"] not in shared:
                        errors.append("Unknown pack resource: " + r["id"])
                elif r["id"] not in local:
                    errors.append("Unknown Tail resource: " + r["id"])
    return errors


def _portable_segments(path):
    parts = path.split("/")
    forbidden = set('<>:"\\|?*')
    for part in parts:
        if (not part or part in (".", "..") or part[-1] in " ." or
                any(c in forbidden or ord(c)<32 or ord(c)==127 for c in part) or
                re.fullmatch(r"(?i)(con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\..*)?", part)):
            raise ValueError("Unsafe or non-portable manifest path")
    return tuple(unicodedata.normalize("NFC", p).casefold() for p in parts)


def validate_manifest(doc):
    from .validate import check_schema
    errors = check_schema(doc, "resource-manifest")
    if errors:
        return errors
    paths = set()
    for f in doc["files"]:
        try:
            key = _portable_segments(f["path"])
            if key in paths:
                errors.append("Duplicate or case/Unicode-colliding manifest path")
            paths.add(key)
        except ValueError as exc:
            errors.append(str(exc))
        errors += check_sources(f["sources"])
    if any(key[:i] in paths for key in paths for i in range(1, len(key))):
        errors.append("Manifest file/directory path collision")
    return errors


def verify_file_bytes(path, expected_sha256, expected_size_bytes):
    """Verify a caller-supplied local file, not a URI; never load/execute it.

    The caller must control and confine the file and prevent races before use.
    This helper alone does not guarantee integrity between verification and load.
    """
    if not re.fullmatch(r"[a-f0-9]{64}", expected_sha256):
        raise ValueError("Expected canonical SHA-256")
    if (type(expected_size_bytes) is not int or expected_size_bytes < 0 or
            expected_size_bytes > 9007199254740991):
        raise ValueError("Expected valid non-negative size")
    digest, count = hashlib.sha256(), 0
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            count += len(block)
            if count > expected_size_bytes:
                return False
            digest.update(block)
    return count == expected_size_bytes and digest.hexdigest() == expected_sha256
