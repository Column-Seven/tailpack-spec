# Cryptographic instance identity (v0.2)

The normative contract is [SPEC.md §3.2.1](../SPEC.md#321-optional-cryptographic-instance-identity). This guide explains implementation and test expectations; it does not define a separate wire protocol.

## Why this feature

A portable definition describes an agent; a cryptographic identity identifies an independently deployed instance. This makes TailPack useful to runtimes such as Buzz without importing their transport, scheduler, Git integration or storage model. The same definition can run on NOCA or another runtime, with a locally controlled signer.

| Object | Portable? | Purpose |
|---|---|---|
| Tail definition | Yes | Behavior, capabilities and identity requirements |
| TailPack | Yes | Definitions and common assets |
| Instance registration | No, maintained by runtime | Binds an instance to a definition version and signer |
| Public key | May be exposed by the runtime as needed | Verification of signatures, authentication |
| Private key or signing handle | No | Protected signing operations |
| Owner attestation | Obtained during authorized deployment, not supplied as an instance credential by a pack | Evidence of a particular owner-agent relationship |

A public key may appear in signed runtime outputs; this does not make it the canonical ID of a portable Tail. Copying a package is not a transfer of ownership or identity.

## Minimal and Buzz-oriented examples

- [Minimal unsigned Tail](../examples/tail-minimal.json): no identity requirement.
- [Auditor Tail](../examples/tail-cryptographic.json): secp256k1, BIP-340, NIP-98 HTTP authentication.
- [Buzz-oriented Tail](../examples/tail-buzz.json): additionally requests NIP-42 and Buzz NIP-OA. This is a compatibility target, not a tested Buzz integration.
- [Full Tail](../examples/tail-full.json): demonstrates the profile alongside the existing canonical fields.
- [Identity profile JSON Schema](../schemas/cryptographic-identity.schema.json): apply to the block if present.

## Deployment sequence

1. Validate the Tail and identity profile; confirm declared permissions and the adapter's capabilities.
2. In the trusted runtime, mint a separate instance key using a maintained cryptographic library and secure randomness, or obtain operator-authorized access to an existing locally registered instance. No model handles private key material.
3. Bind the instance to the definition ID and its version (and, where available, a locally computed definition digest). Persist the association and signing custody outside the pack.
4. If the adapter needs relay authentication or an owner attestation, perform those protocols and verify the resulting association. Never silently publish a profile or create a public relay registration.
5. Use the runtime signer for authorized actions only. Enforce endpoint and tool permissions independently of possession of a key; retain a local audit record without secrets.
6. On a restart, restore the existing instance registration rather than minting a new identity. On an independent import or remix, mint a new key. On rotation, establish a new authorized association, withdraw old service permissions and retain historical attribution.

The owner relationship, signer lifecycle and any package-level publisher signature are separate concerns. An agent signature does not guarantee that its output is correct, that a role is authorized, that history is complete, or that a package was published by a trusted party.

## Protocol references

- [BIP-340](https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki): x-only secp256k1 keys and Schnorr signatures.
- [NIP-01](https://github.com/nostr-protocol/nips/blob/master/01.md): event identity and signing.
- [NIP-98](https://github.com/nostr-protocol/nips/blob/master/98.md): HTTP request authentication; the TailPack profile adds mandatory payload binding for relevant requests and replay protection for state-changing requests.
- [NIP-42](https://github.com/nostr-protocol/nips/blob/master/42.md): relay authentication.
- [Buzz NIP-OA](https://github.com/block/buzz/blob/main/docs/nips/NIP-OA.md): Buzz's proposed owner attestation convention, optional and external to TailPack.

Pin reviewed protocol revisions in a real adapter release. No custom event kinds, relay architecture or transport is required by this feature.

## Runtime acceptance checklist (not yet executed)

The following tests are required before declaring a runtime or Buzz adapter compatible. The repository's structural tests are not cryptographic conformance tests.

| Test | Expected result |
|---|---|
| Old minimal definition loaded | Works without provisioning a key |
| Two independent deployments of one Tail | Distinct public keys |
| Same instance restarted | Same public key, unless explicitly rotated |
| Pack or remix exported | No private key, signing handle, or deployment auth material included |
| Model asks for raw private key or an unauthorized signature | Request blocked |
| NIP-98 correct signed request, authorized endpoint | Accepted |
| Wrong URL, method, expired timestamp, altered body, forged signature or replay of state-changing request | Rejected |
| Valid signature for disallowed operation | Rejected by authorization policy |
| NIP-42 wrong relay or challenge | Rejected |
| Forged or wrong-agent NIP-OA attestation | Rejected |
| Owner attestation valid but action not permitted | Rejected |
| Missing crypto or owner capability | Activation blocked, never silently unsigned |
| Key rotated or revoked | Old key loses current authorization; historical signatures remain attributable |
| Live Buzz agent installation | Fresh identity; authenticate, establish required ownership, execute authorized action and reject unauthorized action |

Use official BIP-340 test vectors and protocol-specific positive and negative cases when implementing an adapter. No production key material should appear in fixtures.
