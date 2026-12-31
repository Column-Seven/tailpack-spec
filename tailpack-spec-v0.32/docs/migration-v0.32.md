# Migration from Tail/TailPack v0.31 to v0.32

This is an additive revision using literal version string "0.32" (not "0.3.2").
1. Preserve original files, resource digests, identity definitions, skills, permissions, execution profiles, memory bindings and other fields.
2. Update the Tail and TailPack version strings, including every embedded or referenced Tail. The version-only helper `migrate_v031` migrates embedded members; migrate referenced files separately.
3. Optionally embed a versioned `behavioral_profile` in a Tail. No new fields are required and no profile is synthesized by migration.
4. Validate each Tail, package and resource manifest offline. Preserve original artifacts and provenance.
5. If importing into adapters that don't support behavioral metadata, record `WARN_BEHAVIORAL_PROFILE_UNPROJECTED` and retain the canonical source. Do not translate interview text or recommendations into system prompts, permissions, model switches, or executable host configuration.
6. For an explicit downgrade, remove only the optional v0.32 block after recording the loss; restore the v0.31 version for all members and validate against the historical schemas. No credentials or instance state are created or transferred.

The v0.31 schemas, prior examples and prior tests remain unchanged. [Archived spec](../SPEC-v0.31.md), [behavioral contract](behavioral-profile.md).
