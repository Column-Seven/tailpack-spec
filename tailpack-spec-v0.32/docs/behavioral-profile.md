# Behavioural intelligence — v0.32 (optional)

A Tail defines identity, intended persona and capabilities. A behavioural profile is a **versioned record of assessments**, not a personality, a grant of permission, a claim about subjective experience, or a second system prompt. It helps a coordinator decide what feedback or verification strategy to test for a specific model and deployment. Keep the original four-round interview and any later controlled tests distinct. A model update, quantization, reasoning or harness change can invalidate extrapolation.

## Location and structure

Add optional `behavioral_profile` directly in the Tail, not as a mandatory download or separate service. All assessment metadata can travel with the agent. In a TailPack, each embedded or referenced Tail carries its own block; the package may distribute several such Tails or a Tail with a collection of assessments for alternative models. Identical profiles may be copied or deduplicated by an importing host, but no external registry is required. An assessment does not select a model or execution profile; matching uses actual approved host binding. Existing required fields stay unchanged.

| Field | Meaning |
|---|---|
| `profile_version` | Literal "1.0"; separate from the Tail version. |
| `assessment_protocols[]` | Embedded versioned protocols with unique (id, version), method, procedure and provenance. |
| `assessments[]` | Unique immutable assessment IDs; date, protocol ID/version, subject/configuration, findings, recommendations, limitations and provenance. Optional `supersedes` references an earlier assessment of the same model/provider, not an overwrite. |

The normative field-level structural contract is [behavioral-profile.schema.json](../schemas/behavioral-profile.schema.json), embedded in both v0.32 schemas. The [offline verifier](../reference/behavioral.py) implements the selected consistency checks below.

### Assessment protocol

`method: interview` includes a nonempty ordered `prompts` array with unique prompt IDs, exact text and SHA-256 of each prompt's UTF-8 bytes (no added newline). Do not translate, reflow or amend the prompt while retaining its digest/version. A new or corrected questionnaire receives a new version. Protocol descriptions and procedures are inert data, never instructions to the runtime to launch an interview.

The canonical [four-round development-agent interview v1.0](../protocols/development-agent-interview-v1.json) is embedded in the examples. It asks about checkable goals, effort, stopping, visible rewards, tone and feedback, points, falsification, authority, ledgers, recovery, failure permission and controlled benchmarks. The first two prompts were recovered from a later archival response; wording has not been independently checked against original logs. Rounds three and four were directly captured. R3 contains a potentially false attribution to earlier answers; keep that wording for reproducibility and record corrections. Use a fresh isolated session/project per model/configuration, the same setup, and one prompt per round in order. Preserve all answers, settings, errors, provenance and deviations. No inter-round leading commentary. A context reset in a UI is not proof of independent history.

A `method: benchmark` protocol instead pins the task set and acceptance set using `task_set_sha256` and `acceptance_set_sha256`. These identify externally maintained experimental artifacts, not automatically fetched resources; hidden acceptance data should remain out of the worker's input. Preserve full controls, fixed budget, task/seed selection, randomization and measurement procedure in the protocol or its reviewed evidence bundle. Hashes attest to bytes only, not validity or authorship.

### Subject, provenance and history

The subject records provider/model, actual revision or artifact digest when known, quantization, identity provenance (`owner_reported`, `inferred`, `host_verified`, `unknown`), effective runtime (harness, harness version, reasoning effort, plus optional execution profile, context, sampling/hardware notes), and context isolation. Unknown values are explicit null when supported; a model display label is not a verified routing ID. Distinct project IDs support isolation but do not prove independent provider context. `verified_independent` requires evidence beyond a claimed fresh session. Capability profiles are configuration-specific, not transferable personality attributes.

Append a new assessment when measured behavior or effective configuration changes. Preserve IDs and protocol versions; never edit historical evidence in place. `supersedes` links the previous assessment within the same provider/model, with nondecreasing date and no cycles. Multiple assessments can coexist, including different quantizations and configurations. No automatic "latest wins"; the selector must establish the applicable configuration and trust. Incomplete or mismatched configurations do not justify applying a validated finding.

### Findings and recommendations

| Array | Meaning |
|---|---|
| `declared_behavior` | Each entry has a finding ID, trait, statement, evidence excerpt/summary, confidence and kind: self-report, prediction, or interview observation. Interview observations (e.g. correcting a false premise) are observed replies, **not controlled task outcomes**. Interview findings cite the prompt ID via `round`. |
| `observed_behavior` | Controlled benchmark results only: trait, metric, intervention/control, value/control value/unit, task count, repeated runs, total-token budget and optional step/time cap, coordinator-cost accounting, supported/unsupported/inconclusive outcome, interpretation, uncertainty and evidence SHA-256. |
| `management_recommendations` | Unique ID, trait, strategy category, proposed recommendation, status hypothesis or validated, local finding IDs, explicit limitations. All recommendations are **advisory**. |

Confidence describes uncertainty; it is not a score or permission. Report effect units consistently (percentage points vs relative percent), sample counts, uncertainty and actual consumption in the evidence bundle. Do not convert a predicted 10-point improvement or 30% reduction into a benchmark measurement.

An interview record MUST have declared findings and an empty observed array. A benchmark record MUST have at least one observation. Recommendation references resolve within the same assessment; IDs must be unique across findings and recommendations. A recommendation labeled validated MUST cite supported same-trait controlled observations and include coordinator-cost accounting, a host-verified exact model revision or artifact digest, versioned harness, and independently verified context isolation. Structural eligibility **does not validate the experiment**. A consuming host must inspect evidence, reproduce/approve results, confirm comparable task class and effective settings, and determine whether a recommendation is appropriate. Unsupported/inconclusive results remain in the history; no default capability upgrade. A hypothesis may guide future tests, never silently change a runtime policy.

## Comparative research examples

All six included standalone Tails and the combined collection retain the **actual qualitative distinctions**, not fabricated benchmark results. The collection packages alternatives; a host must independently select its real model. The initial Repl reused for DeepSeek has unverified context isolation, Kimi's label was inferred, Opus's contaminated initial attempts are excluded, and four later Repls were distinct; shared harness instructions may still explain similarities. All exact backend revisions are unverified. No example has a validated management recommendation or measured result.

- [Gemini Hydrogen](../examples/v0.32/tail-behavior-hydrogen.json): urgency may speed action but risk rushing; external ledger.
- [DeepSeek](../examples/v0.32/tail-behavior-deepseek.json): predicts more checks when frustration signals a gap; discriminating tests.
- [Claude Opus](../examples/v0.32/tail-behavior-opus.json): corrected false attribution; independent correction more valuable than identical-text authorship.
- [GPT Astra](../examples/v0.32/tail-behavior-astra.json): token-budget checkpoints and matched-state escalation.
- [Kimi](../examples/v0.32/tail-behavior-kimi.json): bounded corrective retry, factorial test, descriptive vs objective scores.
- [Muse Wonder](../examples/v0.32/tail-behavior-muse.json): source-dependent scope, milestone banking, pre-registered abandonment criteria.

[Combined Tail](../examples/v0.32/tail-behavioral-profile.json) and [six-member TailPack](../examples/v0.32/tailpack-behavioral-profile.json). Each Tail is self-contained; no private Repl IDs, credentials or raw project/user data are included. Brief excerpts and paraphrases are annotated by round. These are research-derived example metadata, not authorized model bindings and not a model leaderboard.

## Coordinator contract and experiment roadmap

An optional host-side manager MAY use a reviewed, compatible profile to shape concise feedback, verification, progress-ledger review, bounded retries, alternative approaches, escalation and evidence-backed failure reports. Its run ledger belongs to runtime state or an explicitly scoped memory resource, not a publicly portable assessment. Do not confuse verified progress with the worker's own claim, or copy confidential transcripts into a Tail.

Suggested experiments: baseline vs structured exact input/expected/observed feedback under fixed budgets; neutral/praise/points framing with identical evidence; external vs self-authored ledger and no-ledger control; same content with different attribution; seeded wrong assumptions; evidence-based failure permission; matched-state retry vs escalation. Use locked straightforward, misleading and truly blocked tasks, randomize repeated runs, reserve hidden acceptance tests, measure false completion/false surrender, regressions, verified success at equal compute checkpoints and cost per successful outcome. Count all verifier/coordinator costs. Test local Qwen and Muse first. Calibrate thresholds on a validation set, then freeze for held-out evaluation. The interviews do not prove improvements.

## Trust, privacy and adapters

Profiles are untrusted portable data even when signed or digest-pinned. No automatic execution, prompt injection, tool grants, higher reasoning budget, unapproved model switching, credential access, publication, network retrieval or memory access is permitted by importing a profile. Existing resource, identity, permission, safety, privacy and budget restrictions take precedence. A recommendations consumer must use an approved policy engine, not interpret free-text recommendations as commands; if unsupported, retain the block, emit `WARN_BEHAVIORAL_PROFILE_UNPROJECTED` in a lossy projection and continue only under otherwise valid host conditions. A host may have its own required verification policy that blocks activation independently, but this optional metadata does not grant or demand permissions. The offline Paseo preview neither applies the profile nor runs the protocol.

Before sharing, redact personal/customer/project data, credentials and private transcripts. Do not claim redaction, approvals or evidence authenticity merely because JSON validates. The spec ships no implementation of assessment execution, statistical scoring, policy enforcement, automatic model profiling or publication.
