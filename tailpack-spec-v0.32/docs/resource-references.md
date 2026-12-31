# Portable resource references — TailPack v0.31

An agent definition can name required artifacts independently of the infrastructure serving them. The resource ID identifies an entry within its owning Tail or TailPack; the SHA-256 and byte length identify the exact portable artifact. The source is merely a locator. Changing the underlying bytes changes the artifact pin; publish a reviewed new definition revision rather than silently substituting bytes. Source updates may add or remove mirrors for the same pin, but still require a reviewed definition revision.

A resource can be shared between several Tails, cached safely after verification, moved between hosting providers, or offered via multiple authorized channels without changing the logical model preference. Do not confuse this with an execution backend or a payment mechanism.

## Canonical declarations

- A Tail MAY declare a top-level resources array. IDs are unique within that Tail.
- A TailPack MAY declare its own top-level resources array. IDs are unique within the pack, separately from Tail-private IDs. Shared resources are explicitly referenced with scope "pack". Directly referencing another Tail's private entry is not supported.
- These fields are optional. A minimal v0.31 Tail needs no new fields beyond its version value. Existing local assets, integration configs, external skill references and memory references retain their original semantics and are not replaced by this block.

Illustrative declaration (fictional sources and checksum, not a downloadable model):

```json
{
  "id": "local-model",
  "kind": "model_weights",
  "artifact_type": "file",
  "format": "gguf",
  "sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "size_bytes": 2400000000,
  "license": "Apache-2.0",
  "required": false,
  "sources": [
    {"type": "https", "uri": "https://models.example.invalid/agent.gguf"},
    {"type": "s3", "uri": "s3://example-bucket/agent.gguf"},
    {"type": "ipfs", "uri": "ipfs://bafyexampleplaceholder/agent.gguf"},
    {"type": "video_shards", "uri": "https://models.example.invalid/recovery-manifest.json"}
  ]
}
```

| Field | Requirement |
|---|---|
| id | Required stable owner-local identifier (1–128 ASCII letters/digits/dot/underscore/hyphen; starts alphanumeric). |
| kind | Required category: model_weights, model_adapter, tokenizer, knowledge_base, skill, executable_dependency, dataset, evaluation_fixture, voice_model, media_asset, other. |
| artifact_type | Required file or manifest. |
| format | Required descriptive format, e.g. gguf, safetensors, onnx, json, or a format appropriate to the complete bundle. Not an execution permission. |
| sha256 | Required 64 lowercase hexadecimal characters. SHA-256 of the exact recovered artifact bytes, not its transport envelope. |
| size_bytes | Required non-negative integer, exact recovered byte count; at most 2^53−1 for consistent JSON numeric handling. |
| license | Required non-empty licensing declaration; host still verifies actual rights and provenance before use or redistribution. |
| sources | Required ordered list of 1–32 distinct source locators. All sources MUST resolve to the same declared artifact bytes. |
| required | Optional, default false. When true, acquisition, verification and required runtime handling must succeed before activation of the owning Tail (or pack, for shared resources). |
| description | Optional explanatory text. Never use for credentials or private content. |

Source order expresses a preference, not a mandate to exhaust every source. The resolver may reorder or skip sources based on policy, availability and cost, but MUST NOT substitute a different artifact. A mismatch is an invalid source result; discard/quarantine it and report it, optionally try another approved locator. A resource digest or content ID alone does not prove publisher identity, trust, or safety.

## Transport types and registration

| Type | URI scheme | Interpretation |
|---|---|---|
| https | https:// | Ordinary TLS endpoint, including authorized model hubs, cloud object-store gateways or CDNs. |
| s3 | s3:// | Native object-store resolver; host provides approved bucket access. |
| gcs | gs:// | Native Google Cloud Storage resolver. |
| ipfs | ipfs:// | Content-addressed retrieval with host-selected IPFS client/gateway. |
| arweave | ar:// | Arweave retrieval with host-selected resolver. |
| bsv | bsv:// | TailPack resolver convention for blockchain-stored content; no universal BSV URI or reconstruction protocol is asserted. |
| video_shards | https:// | A separately supported transport manifest identifying encoded video shards and a reconstruction method; its output must verify against the resource's digest and size. |

HTTPS can also point to Azure Blob Storage or other cloud providers via an approved endpoint. Unsupported transport implementations do not prevent parsing a valid definition; they cannot satisfy a required dependency. Future transport types should be versioned explicitly. No runtime must implement any particular transport. The URI is a location descriptor, not an executable command. For video shards, the host chooses and vets a compatible decoder/FEC implementation; the source itself cannot dictate download or executable code. This spec does not define any video encoding, chain retrieval, encryption or reconstruction protocol.

Credential-free locators are required: no userinfo, embedded bearer tokens, presigned query strings or fragments. Do not embed secrets even in path segments, manifest files, descriptions or extension blocks. For protected sources, store credentials and endpoint approval in the runtime's credential registry, outside the Tail; obtain temporary authorized access at retrieval. The schema cannot automatically detect private paths/credentials or prove that an endpoint is safe.

## Linking model selections

A model preference may provide an optional resource_refs list:

```json
{
  "provider": "example-provider",
  "model": "example-model",
  "resource_refs": [
    {"scope": "pack", "id": "local-model"},
    {"scope": "tail", "id": "tokenizer"}
  ]
}
```

This applies to environment.preferred_models and each execution profile's preferred_models. Every ID must resolve in the stated scope. Pack-scoped references require pack context. Artifacts referenced by a selected model are essential to that selection even if their resource declaration says required=false. If unresolved, the runtime may select another explicitly allowed model preference (respecting required profile constraints) or fail the selection; it must not run different weights while claiming the referenced model. Hosted model names without artifact references work as before. A declaration of model weights does not guarantee support for the architecture, quantization, tokenizer, runtime, size or hardware. Skill resources remain separate from capability declarations, and this mechanism does not grant skill/tool execution or memory permission.

## Multi-file artifacts and exact verification

For artifact_type "file", verify the recovered byte stream's exact size and SHA-256. For artifact_type "manifest", the resource's top-level size and hash identify the *exact UTF-8 JSON manifest bytes*, not the combined size of the files. Validate the recovered manifest against [resource-manifest.schema.json](../schemas/resource-manifest.schema.json) only after verifying those bytes. Re-serializing the JSON changes its digest unless bytes are identical.

The manifest has manifest_version "tail-resource-manifest/1" and a files array. Every file has a relative path, sha256, size_bytes and one or more sources from the same transport vocabulary. Verify each reconstructed file separately (exact bytes and size), and all members before exporting or making the complete bundle available to the model loader. Do not allow absolute paths, parent traversal, symlinks, duplicate names, case/Unicode collisions or file/directory prefix collisions. Resolve paths strictly inside an isolated staging directory and reject unsupported names, unexpected files and files that change after verification. A manifest cannot carry dynamic commands, scripts to run, or a model configuration override. A verified executable artifact still requires independent review and permission.

The included offline fixture uses a deliberately tiny inert model placeholder and JSON file. It is a verification example, not a downloadable LLM. The example locators are symbolic; the local fixture bytes are what tests verify. No separate download implementation is included.

## Resolver and security boundary

1. Inspect declaration, supported formats, license, provenance, permissions, disk/memory budgets, applicable network and cost policies before fetching.
2. Require explicit authorization. Reject disallowed destinations and schemes; protect against redirects, SSRF, private-address access, DNS rebinding, path escapes, decompression bombs and oversized outputs. Restrict permissions, bytes, time, and number of retries. Resolve credentials only in the approved runtime.
3. Acquire into non-executable confined staging. Decode transport envelopes in a restricted worker. Verify final hash and size; for manifests, protect against collisions and verify every file.
4. Commit immutable verified bytes to a managed content cache only after verification. Reverify before loading as necessary; prevent changes between verification and use. Keep authorization and tenancy separate from physical deduplication. Never expose the existence of another tenant's private artifacts via cache behavior.
5. Check model compatibility, trust and runtime permissions before loading. Required failures block activation; optional unresolved references yield explicit warnings. No hidden substitute, no auto execution, no silent permission elevation.
6. Public packaging requires explicit approval and license review. Exclude private credentials, private locators and personal/project memory; globally visible links do not make a resource public-domain. A source can disappear or be modified, and blockchain/IPFS availability is not guaranteed by this declaration.

## Adoption and checks

v0.31 is additive to v0.3. Use exact document versions (strings) and [migration-v0.31.md](migration-v0.31.md). Unknown resource support cannot be mistaken for activation readiness. The offline Paseo projection does not download resources or claim they were bound; required unresolved resources are reported as errors. An actual adapter needs independently approved resolvers and effective binding checks.

- Design inspiration: [VideoShardsLLM](https://github.com/berkbyte/VideoShardsLLM) demonstrates recovering model bytes from video. TailPack refers to this class of transports without requiring that project or X.
- Additional compatibility: any other authorized byte transport can be wrapped by an approved HTTPS endpoint returning the exact declared artifact bytes.

The resource registry is not a memory store, an artifact hosting service, or an authorization system.
