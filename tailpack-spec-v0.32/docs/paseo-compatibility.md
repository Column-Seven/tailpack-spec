# Paseo compatibility — first reference target (draft)

Status: documented mapping and offline projection; no live daemon or provider test. Paseo is an optional runtime, not a dependency of a Tail.

Basis: [Paseo agent profiles](https://paseo.sh/docs/agent-profiles) and [TypeScript SDK reference](https://paseo.sh/docs/reference/sdk), consulted 2026-12-31. Implementers must pin/test their actual daemon and SDK versions. Saved host profiles are templates applied at creation; editing a saved profile does not update running agents.

## Mapping

| Portable Tail v0.3 | Paseo equivalent | Boundary |
|---|---|---|
| identity.name | create title | Definition ID and version remain in the canonical Tail; optional host labels may refer to a separately recorded definition digest. |
| identity.description / role; profile description | profile usage notes / title | Selection hints; not permission grants. |
| persona.system_prompt, persona_prompt | config.systemPrompt | Additional instructions to the provider harness; layer flattening may be lossy. |
| environment.preferred_models, execution_profiles | config.provider | Resolve using the actual host catalog; the create field contains a single provider/model selection. No guessed IDs or automatic fallback when required. |
| execution profile reasoning_effort | config.thinkingOptionId | Resolve a provider-specific option, not a universal string. Fail activation for unsupported required controls. |
| profile controls, local binding | config.modeId, config.options | Host-specific values from discovery and approved local configuration. Opaque native options are not portable controls. |
| outputs.output_schema | create outputSchema | Verify provider support; validate actual output separately. |
| integrations.mcp.servers | config.mcpServers | Resolve approved servers/transports from a host registry, never from untrusted executable package settings. |
| capabilities.permissions | provider mode, toolPolicy and independent enforcement | Not an equivalence. Tool approval handling only affects requests that reach the policy. |
| capabilities.skills | approved agent skills | Resolve packages, verify digests and inspect instructions before enabling. |
| teaming | create parent, host task orchestration | Team relationships are not runtime addresses. |
| memory.references | external memory resolver | Not a native Paseo memory contract. |
| identity.cryptographic | external signer / identity registry | Not native Paseo identity; unsupported required signing blocks launch. |

For native profile import, map fields with known meaning above. Keep unsupported provider-specific controls under a namespaced extension (e.g. x-paseo) as inert hints, or in a separately stored local binding; never duplicate the canonical portable prompt/identity as a competing authority. An imported provider mode or option must be reviewed and resolved by the host again. Preserve the original source/profile reference for provenance. Do not round-trip a running session, credentials, workspace state or transcripts as a portable agent.

## Offline demonstration

The included reference/paseo_preview.py only produces a **non-executable preview** of the SDK request shape. A host binding is an explicitly supplied, trusted mapping input, not a property shipped in a Tail. Example fake binding for a local compiler:

```json
{
  "provider_selection": "example-provider/example-model",
  "model_preference": {"provider": "ollama", "model": "qwen4:35b-a3b-nvfp4"},
  "thinking_ids": {"low": "example-low", "high": "example-high"},
  "mode_id": "example-mode"
}
```

These values are fictional, not verified Paseo model/option identifiers. An actual adapter discovers the installed providers and models, available modes and controls using the SDK. A model already loaded on a local machine need not be duplicated merely because two profiles have different reasoning settings; use the same model if the runtime supports the controls, otherwise schedule separate supported configurations. Switching a running session is provider/host-feature-dependent and may not be atomic; verify effective settings or start a new instance.

The preview does not map token/temperature/timeout limits to arbitrary provider options. Required unsupported controls cause an error; optional ones warn. It leaves tool preapproval empty, with unmatched requests denied, but this is not an OS sandbox. The actual runtime must enforce Tail restrictions independently; never take the preview as a permission decision. It never adds cwd, credentials, env, agent parent, MCP servers, task prompt or other runtime state.

## Conformance plan for CounterPunch / Origentix

1. Pin the actual Paseo daemon and SDK revision; record provider discovery on the M3 Ultra.
2. Resolve the two profiles of the included compiler Tail to supported local controls.
3. Verify effective provider/model/thinking settings and schema output. Reject unavailable required controls; test optional warnings and offline behavior.
4. Verify denial of undesired tool/network/file actions independently of provider approval policy. Test against real sandbox capabilities, not only a policy object.
5. Test native profile import/export with explicit loss reporting, preserving canonical Tail definition, optional identity, memory refs and revision; do not claim lossless conversion where impossible.
6. Test separate team instances and local memory bindings; no automatic publication or shared personal context.

Until those tests pass, describe Paseo as a compatibility target, not certified support.

## v0.31 resources

The new resources registry and model preference resource_refs are artifact binding requirements, not native Paseo configuration fields. The offline preview cannot resolve them; it warns for unprojected resources and errors when a required Tail resource or the selected model's resource bindings are unresolved. A real host must verify actual recovered bytes and confirm the provider uses those bytes before declaring activation ready. Pack-scoped binding requires pack context. The offline projection remains non-executable.

## v0.32 behavioural profiles

Optional embedded behavioral_profile metadata is retained in the canonical Tail. No native Paseo mapping is claimed. The offline projection emits WARN_BEHAVIORAL_PROFILE_UNPROJECTED and does not inject assessment prompts or management recommendations, change reasoning controls or grant permissions. A compatible host may interpret separately reviewed recommendations matching the effective model/configuration.
