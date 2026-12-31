# v0.2 → v0.3 migration (draft)

The minimum Tail/TailPack fields and cryptographic instance profile remain unchanged. Original v0.2 examples and the identity tests are retained, and SPEC-v0.2.md is the original source document.

1. Copy the package, never mutate a deployed instance. Update each Tail's tail_version and the manifest's tailpack_version independently to "0.3".
2. Preserve identity.id, identity.version, existing persona, capabilities, scope, references and attributes. No identity or cryptographic keys are created, rotated or copied by migration.
3. Optionally add pinned external skills, execution profiles and logical memory references; do not infer them from transcripts or grant access. Validate any default profile name and references.
4. Run structural and semantic validation, review foreign references and existing runtime requirements. Schemas do not guarantee safety, licensing, artifact availability, actual tool permissions or runtime conformance.
5. For a downlevel export explicitly report each unsupported field. A required skill, control, memory reference, identity or policy constraint must not be silently removed on activation. Preserve an untouched original for recovery. A non-executable preview is not permission to run.
6. No migration automatically installs skills, creates instances, resolves credentials, shares memory or publishes a package.

The helper reference.validate.migrate_v02 updates only explicit version fields, including embedded Tails. Referenced files must be migrated individually. It accepts a v0.2-shaped document, not a proof of original conformance. Validate migrated documents before use. New schemas cover the canonical envelope, new blocks, cryptographic profile and selected legacy fields; underdefined/reserved legacy blocks remain open.
