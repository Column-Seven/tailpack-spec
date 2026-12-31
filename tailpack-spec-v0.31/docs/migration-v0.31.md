# v0.3 → v0.31

The explicit spec version string in this release is "0.31" (not "0.3.1"). The v0.3 schemas, examples and identity profile remain unchanged. Version documents individually; never reinterpret existing resource metadata or upgrade a deployed instance automatically.

- A v0.3 Tail can be copied to v0.31 by updating tail_version, with no new required fields. A v0.3 pack must also update tailpack_version and migrate all embedded and referenced Tails to v0.31. The validator enforces matching manifest/member versions.
- Optional resources and model resource_refs may then be introduced. Old arbitrary provider metadata named resource_refs, if present, must be reviewed before migration, because v0.31 gives it explicit meaning. Do not guess hashes, lengths, licences, source ownership, or model bindings.
- A model preference does not need resource_refs for a managed API model.
- The new explicit schemas are tail-v0.31.schema.json, tailpack-v0.31.schema.json and resource-manifest.schema.json. The offline validator routes according to exact document version. The old tail.schema.json and tailpack.schema.json files retain v0.3 semantics so existing consumers can keep using them.
- The version-only helper migrate_v03 does not fetch anything or change identity; migrate referenced files separately and validate the resulting definition. If exporting to v0.3, disclose loss of all resource declarations and links. Never silently downgrade a required resource-dependent activation.
- Existing cryptographic identity, scoped memory, external skills, execution profiles and compatibility definitions keep their meaning. No new permissions, credentials or signatures are introduced.

Review all resource locations, access requirements and licenses before publishing. No publishing, fetching, or instance creation occurs during migration.
