"""Offline structural/semantic validation for v0.3, v0.31 and v0.32.

No reference resolution over a network, executable loading, permission grants,
cryptographic verification or publication. JSON Schema alone is not sufficient.
"""
import json
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit
from jsonschema import Draft202012Validator
from .resources import check_resources, check_model_refs
from .behavioral import check_behavior

ROOT = Path(__file__).resolve().parents[1]


def load_json(file):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result
    def reject_constant(value):
        raise ValueError(f"Not JSON: {value}")
    return json.loads(Path(file).read_text(encoding="utf-8"),
                      object_pairs_hook=unique, parse_constant=reject_constant)


def check_schema(doc, name):
    version_key = {"tail":"tail_version","tailpack":"tailpack_version"}.get(name)
    if version_key and isinstance(doc, dict) and doc.get(version_key) in ("0.31", "0.32"):
        name += "-v" + doc[version_key]
    validator = Draft202012Validator(load_json(ROOT / "schemas" / (name + ".schema.json")))
    return [f"{'/'.join(map(str, e.absolute_path)) or '/'}: {e.message}"
            for e in validator.iter_errors(doc)]


def safe_path(path):
    return (isinstance(path, str) and bool(path) and
            not any(c in path for c in ("\\", ":", "\x00")) and
            not PurePosixPath(path).is_absolute() and
            all(p not in ("", ".", "..") for p in path.split("/")))


def check_skills(skills):
    errors, ids = [], set()
    for sk in skills:
        if isinstance(sk, str):
            if not safe_path(sk):
                errors.append("Unsafe skill path: " + sk)
            continue
        if sk["id"] in ids:
            errors.append("Duplicate external skill id: " + sk["id"])
        ids.add(sk["id"])
        if not safe_path(sk["entrypoint"]):
            errors.append("Unsafe external skill entrypoint")
        try:
            u = urlsplit(sk["source"]["uri"])
            if u.scheme != "https" or not u.hostname or u.username or u.password or u.query or u.fragment:
                errors.append("External skill source must be an HTTPS artifact URI without credentials, query or fragment")
            _ = u.port
        except ValueError:
            errors.append("Invalid external skill URI")
    return errors


def validate_tail(doc, *, public=False, pack_resources=None):
    errors = check_schema(doc, "tail")
    if errors:
        return errors
    cap, env, mem = (doc.get(k, {}) for k in ("capabilities", "environment", "memory"))
    perms = cap.get("permissions", {})
    errors += check_skills(cap.get("skills", []))
    if doc["tail_version"] in ("0.31", "0.32"):
        errors += check_resources(doc.get("resources", []))
        errors += check_model_refs(env, doc.get("resources", []), pack_resources)
    if doc.get("behavioral_profile") is not None:
        errors += check_behavior(doc["behavioral_profile"])
    if env.get("default_execution_profile") not in (None, *env.get("execution_profiles", {})):
        errors.append("Unknown default_execution_profile")
    refs = mem.get("references", [])
    if len({r["id"] for r in refs}) != len(refs):
        errors.append("Duplicate memory reference id")
    if mem.get("mode") == "none" and refs:
        errors.append("Memory references conflict with memory.mode=none")
    if mem.get("mode") == "required" and perms.get("memory_read") is False:
        errors.append("Required memory conflicts with memory_read=false")
    for r in refs:
        if (public or doc["distribution"].get("public") is True) and r["scope"] != "catalog":
            errors.append("Public package must omit private/project memory references")
        if r.get("required", False) and perms.get("memory_read") is False:
            errors.append("Required memory reference conflicts with memory_read=false")
        if "://" in r["ref"] or r["ref"].startswith(("env:", "secret:", "credential:")):
            errors.append("Memory ref must be a logical identifier, not a URL or secret reference")
    integrations = doc.get("integrations", {})
    if perms.get("tool_use") is False:
        mcp = integrations.get("mcp", {})
        for declarations in (integrations.get("tools", []),
                             mcp.get("servers", []) if isinstance(mcp, dict) else [],
                             mcp.get("tools", []) if isinstance(mcp, dict) else []):
            if isinstance(declarations, list) and any(isinstance(t, dict) and t.get("required") is True for t in declarations):
                errors.append("Required integration conflicts with tool_use=false")
    return errors


def validate_pack(doc, base=None):
    """When base is supplied, verify references and pack-local IDs, not assets."""
    errors = check_schema(doc, "tailpack")
    if errors:
        return errors
    public = doc["distribution"].get("public") is True
    pack_resources = doc.get("resources", []) if doc["tailpack_version"] in ("0.31", "0.32") else None
    if pack_resources is not None:
        errors += check_resources(pack_resources)
    errors += check_skills(doc.get("shared", {}).get("skills", []))
    for key in ("assets", "integrations"):
        for path in doc.get("shared", {}).get(key, []):
            if not safe_path(path):
                errors.append("Unsafe shared path: " + path)
    ids, paths = set(), set()
    for item in doc["tails"]:
        if "ref" in item:
            path = item["ref"]
            if not safe_path(path) or path in paths:
                errors.append("Unsafe or duplicate Tail reference: " + path)
                continue
            paths.add(path)
            if base is None:
                errors.append("Package root required to validate referenced Tail: " + path)
                continue
            try:
                root = Path(base).resolve()
                p = (root / path).resolve()
                if not p.is_relative_to(root) or not p.is_file():
                    raise ValueError("Missing or escaping reference")
                tail = load_json(p)
            except (OSError, ValueError) as exc:
                errors.append(f"Invalid Tail reference {path}: {exc}")
                continue
        else:
            tail = item
        if not isinstance(tail, dict) or tail.get("tail_version") != doc["tailpack_version"]:
            errors.append("Tail version must match TailPack version")
            continue
        nested = validate_tail(tail, public=public, pack_resources=pack_resources)
        errors += nested
        if nested:
            continue
        id_ = tail["identity"]["id"]
        if id_ in ids:
            errors.append("Duplicate Tail ID in package: " + id_)
        ids.add(id_)
    return errors


def migrate_v02(doc):
    """Version-document migration only; never creates capabilities or a deployment."""
    from copy import deepcopy
    out = deepcopy(doc)
    if out.get("tail_version") == "0.2":
        out["tail_version"] = "0.3"
    elif out.get("tailpack_version") == "0.2":
        out["tailpack_version"] = "0.3"
        out["tails"] = [migrate_v02(t) if "tail_version" in t else t for t in out["tails"]]
    else:
        raise ValueError("Expected explicit v0.2 Tail or TailPack")
    return out


def migrate_v03(doc):
    """Version-only document migration; migrate referenced Tail files separately."""
    from copy import deepcopy
    out = deepcopy(doc)
    if out.get("tail_version") == "0.3":
        out["tail_version"] = "0.31"
    elif out.get("tailpack_version") == "0.3":
        out["tailpack_version"] = "0.31"
        out["tails"] = [migrate_v03(t) if "tail_version" in t else t for t in out["tails"]]
    else:
        raise ValueError("Expected explicit v0.3 Tail or TailPack")
    return out


def migrate_v031(doc):
    """Version-only migration. Referenced Tail files are migrated separately."""
    from copy import deepcopy
    out = deepcopy(doc)
    if out.get("tail_version") == "0.31":
        out["tail_version"] = "0.32"
    elif out.get("tailpack_version") == "0.31":
        out["tailpack_version"] = "0.32"
        out["tails"] = [migrate_v031(t) if "tail_version" in t else t for t in out["tails"]]
    else:
        raise ValueError("Expected explicit v0.31 Tail or TailPack")
    return out


def validate_behavior(profile):
    """Structure and consistency only; does not establish evidential truth."""
    errors = check_schema(profile, "behavioral-profile")
    return errors if errors else check_behavior(profile)


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("document", type=Path)
    args = p.parse_args()
    try:
        doc = load_json(args.document)
        if isinstance(doc, dict) and "manifest_version" in doc:
            from .resources import validate_manifest
            errors = validate_manifest(doc)
        elif isinstance(doc, dict) and "profile_version" in doc:
            errors = validate_behavior(doc)
        else:
            errors = (validate_pack(doc, args.document.parent) if isinstance(doc, dict) and "tailpack_version" in doc
                      else validate_tail(doc))
    except (OSError, ValueError) as exc:
        errors = [str(exc)]
    for error in errors:
        print(error)
    print("INVALID" if errors else "VALID (document checks only)")
    raise SystemExit(bool(errors))
