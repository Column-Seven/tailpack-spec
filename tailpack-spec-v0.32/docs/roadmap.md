# v0.32 direction and inherited roadmap

The optional [behavioural profile](behavioral-profile.md) is introduced in v0.32. Next: run locked matched-budget experiments with local models, independent verification and held-out tasks; validate recommendations before using them. Preserve immutable assessment history, measure coordinator costs, and pilot advisory profile ingestion in a real runtime.

The optional [resource registry](resource-references.md) is introduced in v0.31. Next: implement approved transport resolvers and verified cache/binding in a real runtime; the core specification does not mandate a host or distribution network.

Proposed v0.3 adds profile portability, content-pinned skill references and logical memory references. The first runtime pilot is Paseo ([mapping and acceptance plan](paseo-compatibility.md)); CASPA capability discovery is an optional downstream service ([proposal](caspa-catalog.md)). Remaining v0.2 proposals below still apply except where explicitly expanded in SPEC.md.

## Historical v0.2 scope

The purpose of v0.2 is to make TailPack definitions more useful to real runtimes such as Buzz while retaining the original platform-independent contract. The nine possible enhancements were re-evaluated against that purpose. An identity-only change with necessary trust and adapter semantics is the current implementation scope; other areas are candidates, not implicit requirements.

| Area | Decision for v0.2 | Rationale / follow-on |
|---|---|---|
| Identity | **Specified** | Optional secp256k1/BIP-340 requirements per deployed instance, independent of definition ID. |
| Distribution | **Deferred** | Package signatures and content hashes require an agreed canonical manifest, deterministic asset hashing, path and duplicate handling, and publisher trust. Instance authentication does not imply package authenticity. |
| Trust | **Narrowly specified** | Optional Buzz NIP-OA owner attestation; verification, custody and external authorization boundary. General trusted issuer and delegation model deferred. |
| Teaming | **Unchanged** | Existing handoffs and escalations are retained. Authority and approval relations require tested orchestration and explicit policy enforcement. |
| Lifecycle | **Narrowly specified** | Instance creation, restart, cloning, rotation and revocation boundaries defined. General execution state machine deferred. |
| Events | **Deferred** | Use required authentication protocols as-is. No custom event kinds, event bus, subscription contract or signed action format until a concrete runtime pilot establishes needs. |
| Artifacts | **Deferred** | Content-addressed inputs/outputs need clear hashing, storage, representation and confidentiality contracts. A local runtime can implement them without changing TailPack. |
| Governance | **Narrowly specified** | Identity cannot grant permissions or bypass existing approvals; signer isolation, authorization and activation refusal required. General approval thresholds and distributed revocation deferred. |
| Compatibility | **Narrowly specified** | Capability identifiers and loss/activation rules for the identity profile; NIP-98/NIP-42/Buzz NIP-OA supported as declared requirements. No mandatory relay or signed-event transport. |

## Recommended pilot

1. Preserve the original v0.1b assets and validate additive version migration.
2. Implement an identity-capable adapter using a protected signing backend and external protocol test vectors.
3. Test a single deployed Tail with Buzz; test independent clones and rejected unauthorized operations.
4. Exercise a NOCA or alternative runtime without a relay, to verify that the portable identity profile is not dependent on Buzz.
5. Use an OrchestraDB multi-agent workload to establish needs for verifiable artifact approval, explicit authority and checkpoint states.
6. Extend the spec only where two or more real workflows establish a durable interoperable contract.

For signed package manifests or signed workflow records, define canonical serialization, signature scope, trust roots and replay resistance before assigning fields or event kinds. Keep cryptographic attribution separate from correctness, completeness and authorization.
