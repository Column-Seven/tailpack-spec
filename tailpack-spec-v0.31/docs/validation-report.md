# v0.31 build verification — 2026-12-31

Base: the previously delivered v0.3 archive, with v0.3 SPEC preserved verbatim as SPEC-v0.3.md; original v0.2 SPEC, all old schemas, v0.2/v0.3 fixtures and earlier unit test files remain unchanged.

- 48 unittest cases passed: 29 inherited cases and 19 new v0.31 cases, with multiple negative checks within cases.
- Draft 2020-12 meta-validation passed for Tail v0.31, TailPack v0.31 and resource manifest schemas. The cryptographic identity profile remains byte-identical.
- New Tail and TailPack examples validate, including shared resource scopes and member path resolution. The fixture manifest validates and each tiny local artifact passes its exact size and SHA-256 check.
- Negative tests cover absent required metadata, bad digest/size, resource/locator duplication, invalid or credential-bearing locators, missing resource references, invalid document versions, manifest path traversal/collisions, and altered manifest/member bytes. The offline Paseo projection fails required unresolved resource requests.
- No live model, URI, CDN, cloud bucket, chain, IPFS node, video decoder, memory store, daemon or CASPA service accessed. The remote locators are illustrative; only local inert fixture bytes were tested.
- The file helper verifies a caller-supplied local artifact, not its authorization or safety. Production retrieval, sandboxing, race-resistant caching and model loading/attestation are not implemented or validated by this package.

This is a proposed v0.31 revision; GitHub was not changed during preparation. For the original v0.3 verification, see [historical report](validation-report-v0.3.md).
