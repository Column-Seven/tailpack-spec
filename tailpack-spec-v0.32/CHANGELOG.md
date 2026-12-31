# Changelog

## v0.32 — behavioural intelligence

- Add an optional, embedded versioned behavioral profile with pinned assessment protocols, model/runtime provenance, immutable assessment history, separate declared behavior and observed benchmark results, and evidence-linked advisory recommendations.
- Include the frozen four-round interview and six standalone model examples plus a comparative collection and pack. Interview claims remain hypotheses, including context-isolation caveats.
- Add versioned standalone schemas, offline semantic validation, additive migration, regression tests and loss reporting in the Paseo preview.
- Preserve all v0.31 and earlier schemas, examples, resource integrity and identity semantics. No automatic assessment, policy application, model routing or activation is implemented.

## v0.31 — portable resource references

- Add optional Tail-private and TailPack-shared artifact registries with content SHA-256, size, format, license and required status.
- Add multiple credential-free source locators (HTTPS, S3, Cloud Storage, IPFS, Arweave, BSV resolver convention and video-shard manifests); one digest identifies the recovered bytes independently of transport.
- Add selected-model resource bindings with explicit scope, and verified multi-file manifest format.
- Add versioned v0.31 schemas, offline resource reference/manifest checks and local byte verification, migration helper, fixtures, and regression tests.
- Preserve v0.3 schemas, examples, and all cryptographic identity semantics. No real transport resolver, automatic downloading, publication or agent activation is included.

## v0.3 — proposed draft

- Retain the original v0.2 source, example fixtures, cryptographic schema and tests.
- Add named execution profiles, pinned external skill references, and scoped logical memory references.
- Add standalone Tail and TailPack document schemas, offline validation, migration helper, new fixtures and an offline Paseo SDK request preview.
- Document optional Paseo interoperability and the proposed CASPA capability catalogue; neither is required by the core spec.
- Preserve permission and signer boundaries: no implicit tool grants, credentials, publication, or private memory sharing.
- No runtime adapter, external skill retrieval, live Paseo test, CASPA implementation, signing backend or full legacy-field validator is supplied.

## v0.2 — draft

- Add optional `identity.cryptographic` for deployed instance identity using secp256k1 and BIP-340. The existing portable definition ID and minimum Tail fields are unchanged.
- Declare NIP-98 HTTP auth, NIP-42 relay auth and an optional Buzz NIP-OA owner-attestation profile, without requiring Buzz or Nostr infrastructure.
- Specify runtime provisioning, protected signing, instance isolation, clone/restart behavior, key rotation and authorization boundaries. Private keys never travel in packages.
- Define adapter capability declarations, structured identity warnings/errors, and fail-closed activation for unsupported requirements.
- Clarify the additive migration from v0.1b and update example versions.
- Add JSON Schema for the identity profile, executable structural tests, integration test checklist and roadmap.
- No runtime signer, full Tail schema validator, live Buzz integration, relay, package signing, artifact protocol or execution state machine supplied in this draft.

## v0.1b

Original portable Tail/TailPack definitions, adapter model, permissions, validation rules and packaging conventions.
