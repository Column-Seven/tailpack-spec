"""Offline, non-executable projection of a Tail to the Paseo SDK create shape.

Host binding is an explicit trusted input, NOT supplied by the Tail. No SDK,
provider calls, file execution, MCP installation or launch permission.
"""
from copy import deepcopy
from .validate import validate_tail


def project(tail, binding, profile_id=None):
    errors = validate_tail(tail)
    warnings = []
    if errors:
        return {"activation_ready": False, "request_preview": None, "errors": errors, "warnings": []}
    env = tail.get("environment", {})
    profile_id = profile_id or env.get("default_execution_profile")
    profiles = env.get("execution_profiles", {})
    if profile_id is not None and profile_id not in profiles:
        return {"activation_ready": False, "request_preview": None, "errors": ["Unknown execution profile"], "warnings": []}
    profile = profiles.get(profile_id, {})
    required = set(profile.get("required", []))
    def missing(field, reason):
        (errors if field in required else warnings).append(
            {"code": ("ERR_" if field in required else "WARN_") + "CONTROL_UNMAPPED",
             "field": field, "reason": reason})
    models = profile.get("preferred_models", env.get("preferred_models", []))
    # Exact provider/model binding required for a resolved request preview.
    selection = binding.get("provider_selection")
    selected = binding.get("model_preference")
    if not isinstance(selection, str) or "/" not in selection or not all(selection.split("/", 1)):
        errors.append("Host-discovered Paseo provider and model ID required")
    if models and (selected not in models or not selection):
        missing("preferred_models", "No confirmed host mapping to a declared preference")
    if tail.get("resources") or any(m.get("resource_refs") for m in models):
        warnings.append({"code":"WARN_RESOURCE_RESOLUTION_UNSUPPORTED","field":"resources","reason":"This preview cannot acquire, verify, or bind model artifacts."})
    if any(r.get("required") for r in tail.get("resources", [])) or (isinstance(selected, dict) and selected.get("resource_refs")):
        errors.append({"code":"ERR_REQUIRED_RESOURCE_UNRESOLVED","field":"resources","reason":"Offline preview cannot resolve required dependencies."})
    cfg = {"provider": selection}
    # Only exact host-approved mode/controls, never user-supplied commands or grants.
    if binding.get("mode_id"):
        cfg["modeId"] = binding["mode_id"]
    if "reasoning_effort" in profile:
        thinking = binding.get("thinking_ids", {}).get(profile["reasoning_effort"])
        if thinking:
            cfg["thinkingOptionId"] = thinking
        else:
            missing("reasoning_effort", "No host-discovered thinking option mapping")
    # Other controls need adapter support and verification; do not guess provider option keys.
    for key in ("temperature", "max_output_tokens", "timeout_ms"):
        if key in profile:
            missing(key, "Not implemented by this offline projection")
    persona = tail["persona"]
    base = persona.get("system_prompt", "")
    extra = persona.get("persona_prompt", "")
    cfg["systemPrompt"] = "\n\n".join(x for x in (base, extra) if x)
    if base and extra:
        warnings.append({"code":"WARN_PROMPT_LAYERING","field":"persona","reason":"Paseo additional system prompt is flattened; precedence not guaranteed."})
    cfg["toolPolicy"] = {"preapproved": [], "unmatched": "deny"}
    request = {"config": cfg, "title": tail["identity"]["name"]}
    if tail.get("outputs", {}).get("output_schema") is not None:
        request["outputSchema"] = deepcopy(tail["outputs"]["output_schema"])
        warnings.append({"code":"WARN_OUTPUT_SCHEMA_UNVERIFIED","field":"outputs.output_schema","reason":"Target provider support not verified."})
    for block in ("memory", "feeds", "integrations", "teaming", "interfaces", "trust", "lifecycle", "economics", "inputs", "extensions"):
        if tail.get(block):
            warnings.append({"code":"WARN_FIELD_UNPROJECTED","field":block,"reason":"Retained in source; requires host-side handling."})
    if tail.get("behavioral_profile"):
        warnings.append({"code":"WARN_BEHAVIORAL_PROFILE_UNPROJECTED","field":"behavioral_profile","reason":"Assessment metadata retained in canonical source; no automatic prompt injection, policy application or benchmark execution."})
    if tail["capabilities"].get("skills"):
        warnings.append({"code":"WARN_SKILLS_UNRESOLVED","field":"capabilities.skills","reason":"Skill acquisition and approval are not implemented."})
    if tail["identity"].get("cryptographic"):
        errors.append({"code":"ERR_IDENTITY_UNSUPPORTED","field":"identity.cryptographic","reason":"No runtime instance signer is implemented."})
    if any(value is False for value in tail["capabilities"].get("permissions", {}).values()):
        warnings.append({"code":"WARN_PERMISSION_ENFORCEMENT_UNVERIFIED","field":"capabilities.permissions","reason":"Paseo toolPolicy is not a sandbox; host must independently enforce restrictions."})
    return {"activation_ready": False, "request_preview": request if not errors else None,
            "errors": errors, "warnings": warnings}
