# Changelog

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
