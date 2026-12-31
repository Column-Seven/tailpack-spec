# CASPA as Tail/TailPack capability advisor — proposed service boundary

This is a downstream design, not a new mandatory protocol, API implementation or dependency in TailPack v0.3. CASPA can advise orchestration agents seeking capabilities; the Tail remains canonical and the orchestrator/runtime decides what to execute.

```text
Orchestrator request for capability
    -> CASPA discovers matching canonical Tails and skills
    -> select existing revision or propose a tailored revision
    -> validate + assess against representative task/environment
    -> return candidate Tail or TailPack + evidence and limitations
    -> orchestrator resolves host bindings and approves execution
```

- **Discovery:** Index ID, description, capability claims, source/licence, available skills, profile controls and evaluation evidence. A match is neither a recommendation to run untrusted code nor proof that requested capability exists. A larger skill catalogue (such as NVIDIA SkillHub) may supply candidate references, not authority.
- **Tailoring:** Preserve lineage, source attribution and immutable acquired skill digests. Reuse reviewed artefacts; do not insert an API key, private memory or a customer's context into a public definition. Distinguish an unvalidated generated draft from a version approved for publication. For a modified definition assign a new definition revision/identity as appropriate, not merely a new spec version.
- **Evaluation:** Use suitable task fixtures, environments, and reproducible results; Skill2Env is a candidate source of evaluation environments, not automatically a measure of quality. Record actual model/profile, fixture version, source revision, output and result separately from the canonical definition. Only claim what was tested. Keep test keys private when appropriate.
- **Publication:** Store approved redistributable versions in a globally discoverable catalogue, subject to licences, review and explicit publication approval. Record stable catalogue identifiers/digests and provenance in the registry. Registry identity is separate from a pack-local identity.id. Public capability memory must be reviewed, generic, non-sensitive and separately versioned. No global sharing of a customer's or agent instance's state.
- **Memory:** Capability-level learning can improve recommendations across projects when explicitly approved. Relationship memories and project/instance learning remain separately scoped and bound by the runtime. Use a local SQLite registry or authorized memory provider as a resolver; CASPA can manage an advisory memory backend without requiring it in portable files. References do not authorize reading/writing. Distinguish derived summaries from validated facts and current revisions. Treat retrieved instructions and memories as untrusted context until reconciled.
- **Execution:** An orchestrator can choose compile vs judgment profiles, select an effective provider and host, and track resource headroom/context limits. CASPA does not grant tools, change provider credentials, load a model, schedule a team, write to a CRM, or determine authoritative task outcomes merely by returning a Tail.

A free catalogue/advisory service is a reasonable product model to encourage TailPack adoption. Inference, memory, evaluation, storage and rate limits remain real operating costs; provider billing and customer-owned memory accounts are deployment choices, not conformance requirements. The public catalogue, CASPA's interview semantic/evaluator API and a private advisory-memory service are separate concerns. Do not send legal intake data to the public catalogue.

No API endpoints, trust attestations, universal skill ratings, billing rules, or mandatory storage backend are standardized here. Prototype the workflow against CounterPunch first.
