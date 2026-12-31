# Draft build verification — 2026-12-31

Source: supplied TailPack v0.2 ZIP (archive commit comment 7da9cc962ff297c6a853228ba865097e6cd683b0).

- 29 unittest cases passed: 10 original cryptographic identity cases and 19 new v0.3 cases.
- JSON Schema Draft 2020-12 meta-validation passed. Both schemas embed the original cryptographic profile unchanged.
- All v0.3 Tail examples and the multi-Tail example pack passed document checks, including resolution of its two Tail references.
- Version-only migration of all original Tail examples passed. The original v0.2 pack manifest's referenced files were never provided; its migrated envelope validates but resolution does not. The new example is self-contained at the Tail-reference level.
- Original SPEC, cryptographic schema, identity tests, identity design and root example JSON files preserved byte-for-byte.
- Negative checks cover invalid required controls, missing host mappings, unsupported crypto identity, invalid pins and paths, private catalogue misuse, required tool/memory permission conflicts, duplicate IDs, duplicate JSON keys, missing references and symlink escape.
- Paseo request-preview checks use a fictional trusted host binding. No actual daemon, local LLM, provider, skill URI, memory resolver, signer, CASPA endpoint, or production deployment was accessed. Full runtime conformance, archive acquisition, cryptographic operations, publishing, and comprehensive validation of legacy/reserved fields remain untested.

The project is a review draft, not a published v0.3 release.
