"""Offline integrity and cross-reference checks; never executes or applies a profile."""
from datetime import date
from hashlib import sha256
from collections import Counter

def check_behavior(profile):
    errors = []
    protocols, assessments = {}, {}
    for p in profile["assessment_protocols"]:
        key = (p["id"], p["version"])
        if key in protocols:
            errors.append(f"Duplicate assessment protocol: {key}")
        protocols[key] = p
        seen = set()
        for prompt in p.get("prompts", []):
            if prompt["id"] in seen:
                errors.append(f"Duplicate prompt ID in {key}")
            seen.add(prompt["id"])
            if sha256(prompt["text"].encode("utf-8")).hexdigest() != prompt["sha256"]:
                errors.append(f"Prompt digest mismatch: {key}/{prompt['id']}")
    for a in profile["assessments"]:
        aid = a["id"]
        if aid in assessments:
            errors.append(f"Duplicate assessment ID: {aid}")
        assessments[aid] = a
        try:
            if date.fromisoformat(a["assessed_on"]).isoformat() != a["assessed_on"]:
                raise ValueError("Noncanonical date")
        except ValueError:
            errors.append(f"Invalid assessment date: {aid}")
        protocol = protocols.get((a["protocol_id"], a["protocol_version"]))
        if protocol is None:
            errors.append(f"Unresolved protocol: {aid}")
        else:
            if protocol["method"] == "interview":
                if not a["declared_behavior"] or a["observed_behavior"]:
                    errors.append(f"Interview must contain declared findings and no benchmark observations: {aid}")
                rounds = {x["id"] for x in protocol["prompts"]}
                for x in a["declared_behavior"]:
                    if x.get("round") not in rounds:
                        errors.append(f"Unresolved interview round: {aid}/{x['id']}")
            elif not a["observed_behavior"]:
                errors.append(f"Benchmark must contain observed results: {aid}")
        all_entries = a["declared_behavior"] + a["observed_behavior"] + a["management_recommendations"]
        if any(n > 1 for n in Counter(x["id"] for x in all_entries).values()):
            errors.append(f"Duplicate finding or recommendation ID: {aid}")
        claims = {x["id"]: x for x in a["declared_behavior"]}
        obs = {x["id"]: x for x in a["observed_behavior"]}
        for rec in a["management_recommendations"]:
            targets = rec["evidence_refs"]
            if len(set(targets)) != len(targets):
                errors.append(f"Duplicate recommendation reference: {aid}/{rec['id']}")
            if any(r not in claims and r not in obs for r in targets):
                errors.append(f"Unresolved recommendation reference: {aid}/{rec['id']}")
            if rec["status"] == "validated":
                subject = a["subject"]
                # A validated label is only structurally eligible; the host must corroborate evidence and settings.
                if (not protocol or protocol["method"] != "benchmark" or
                    subject["identity_status"] != "host_verified" or
                    subject["context_isolation"] != "verified_independent" or
                    not subject["provider"] or
                    not (subject["revision"] or subject.get("artifact_sha256")) or
                    not subject["runtime"]["harness"] or not subject["runtime"]["harness_version"]):
                    errors.append(f"Validated recommendation lacks independently attributable benchmark conditions: {aid}/{rec['id']}")
                if any(r not in obs or obs[r]["outcome"] != "supported" or
                       obs[r]["trait"] != rec["trait"] or
                       not obs[r]["total_cost_includes_coordinator"] for r in targets):
                    errors.append(f"Validated recommendation requires supported same-trait benchmark evidence including coordinator cost: {aid}/{rec['id']}")
    for aid, a in assessments.items():
        previous = a.get("supersedes")
        if previous is not None:
            prior = assessments.get(previous)
            if prior is None or previous == aid:
                errors.append(f"Unresolved or self-referential supersedes: {aid}")
            elif (prior["subject"]["model"], prior["subject"]["provider"]) != (a["subject"]["model"], a["subject"]["provider"]) or prior["assessed_on"] > a["assessed_on"]:
                errors.append(f"Supersedes must preserve model and chronology: {aid}")
        seen = {aid}
        while previous in assessments:
            if previous in seen:
                errors.append(f"Assessment history cycle: {aid}")
                break
            seen.add(previous)
            previous = assessments[previous].get("supersedes")
    return errors
