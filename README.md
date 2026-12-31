# TailPack

**A specification for defining, packaging, and sharing portable AI agents.**

A Tailpack describes not only:

- **Who the agent is** — identity.
- **What it knows** — knowledge and memory.
- **What it can do** — capabilities and resources.
- **How it should work** — instructions and methodology.
- **How it behaves** — model-specific behavioural characteristics.
- **How it should be managed** — evidence-informed orchestration strategies.
- **How those characteristics can be verified** — reproducible assessments.

These descriptions are portable and independent of the orchestration framework.

A **Tail** is the smallest complete portable unit of agent definition. It describes a single agent's identity, behavior, capabilities, interfaces, and runtime expectations — everything needed to understand what an agent is, what it can do, and how it should work. A Tail is to an AI agent what a Dockerfile is to a container: the canonical source of truth.

A **TailPack** is a container for one or more Tails, bundled with shared assets, integration configs, and compatibility metadata. It is the unit of packaging, sharing, and deployment.

---

## Why TailPack exists

There are emerging standards for tools (MCP), agent-to-agent communication (A2A), reusable skills (SKILL.md), and project context (AGENTS.md). But there is still no clear, interoperable way to define a *complete agent* and move it between systems.

TailPack fills that gap.

It defines a structured way to package agent identity, behavior, feeds, distribution metadata, and governance signals — so agents can be shared, versioned, composed, and adapted across environments.

---

## Quick example

A minimal Tail — a valid, complete agent definition:

```json
{
  "tail_version": "0.32",
  "identity": {
    "id": "assistant",
    "name": "Assistant"
  },
  "persona": {
    "system_prompt": "You are a helpful assistant."
  },
  "capabilities": {
    "skills": [],
    "modalities": { "text": true },
    "permissions": { "tool_use": false }
  },
  "distribution": {
    "license": "custom",
    "remixable": true,
    "attribution_required": true,
    "compatibility_targets": ["open-tailpack"],
    "provenance": { "derived_from": null }
  }
}
```

That's it. Identity, behavior, capabilities, distribution. Everything else is optional.

v0.2 also allows a Tail to declare an independently provisioned cryptographic identity for each deployed instance. The portable package carries only the requirements, never the private key. See [identity example](examples/tail-cryptographic.json) and [Buzz-oriented example](examples/tail-buzz.json). Nostr authentication and Buzz owner authorization are optional compatibility capabilities, not runtime dependencies. See [identity design and acceptance tests](docs/cryptographic-identity.md).

For v0.32, see [behavioural assessment collection](examples/v0.32/tail-behavioral-profile.json), [six-model example pack](examples/v0.32/tailpack-behavioral-profile.json), the [four-round interview](protocols/development-agent-interview-v1.json), and [behavioural profile contract](docs/behavioral-profile.md). Each standalone example includes its own embedded protocol and one model assessment; all findings are interview-derived and no benchmark outcomes are claimed.

For v0.31, see [standalone resource Tail](examples/v0.31/tail-resources.json), [shared-resource TailPack](examples/v0.31/tailpack-resources.json), and [resource contract](docs/resource-references.md). Remote locators are illustrative, and the tiny included fixtures are not real models.

For the v0.3 examples see [full Tail](examples/v0.3/tail-full.json), [compiler with two profiles](examples/v0.3/tail-compiler.json), and a [resolvable TailPack manifest](examples/v0.3/tailpack-full.json). The original v0.2 examples remain in examples/ for regression and historical use. The external artifact and memory identifiers in the full example are illustrative, not live resources.

---

## Design principles

- **Portable** — not tied to any platform or runtime
- **Composable** — supports multi-agent structures via TailPacks
- **Credential-free portability** — share agent definitions, not deployed signing keys
- **Explicit** — avoids hidden behavior; feeds and inputs are declared, not inferred
- **Adapter-friendly** — designed to export lossily into other ecosystems (SKILL.md, MCP, AGENTS.md)
- **Incremental** — a minimal valid Tail fits in a single screen; the full schema grows with your needs

---

## Relationship to other standards

TailPack complements, rather than replaces, existing standards:

- **MCP** — TailPack references MCP for tool wiring. It does not replace MCP.
- **A2A / ACP** — TailPack does not define inter-agent communication. Teaming metadata informs runtimes that use these protocols.
- **SKILL.md** — TailPack exports skills in SKILL.md format via adapters. Skills are a component of a Tail, not the whole definition.
- **AGENTS.md** — TailPack may emit AGENTS.md as a compatibility artifact. AGENTS.md provides project context; TailPack defines the agent itself.

For more detail, see [docs/concepts.md](docs/concepts.md).

---

## What's in the spec

The [full specification](SPEC.md) defines:

- **Tail schema** — 19 top-level blocks covering identity, persona, capabilities, inputs, outputs, feeds, memory, interfaces, integrations, environment, teaming, economics, trust, lifecycle, distribution, resources, behavioural profile, and extensions
- **TailPack container** — packaging format for one or more Tails with shared assets and compatibility metadata
- **Adapter model** — a first-class system for lossy export/import with explicit warning annotations
- **Validation rules** — including portable [Tail v0.32](schemas/tail-v0.32.schema.json) and [TailPack v0.32](schemas/tailpack-v0.32.schema.json) structural schemas, semantic interlocks and the unchanged [cryptographic identity profile schema](schemas/cryptographic-identity.schema.json)
- **Versioning** — explicit spec versioning with semantic intent

---

## Repository structure

```
tailpack/
  README.md
  SPEC.md
  LICENSE
  examples/
    v0.32/
      (six standalone behavioral Tail examples, collection, and resource fixtures)
    v0.31/
      (resource and manifest fixtures)
    v0.3/
      (new versioned fixtures)
    tail-minimal.json
    tail-full.json
    tailpack-full.json
    tail-cryptographic.json
    tail-buzz.json
  schemas/
    cryptographic-identity.schema.json
    tail.schema.json
    tailpack.schema.json
    tail-v0.31.schema.json
    tailpack-v0.31.schema.json
    resource-manifest.schema.json
    tail-v0.32.schema.json
    tailpack-v0.32.schema.json
    behavioral-profile.schema.json
  protocols/
    development-agent-interview-v1.json
  tests/
    test_identity_profile.py
    test_v03.py
    test_v031.py
    test_v032.py
  docs/
    concepts.md
    cryptographic-identity.md
    roadmap.md
    paseo-compatibility.md
    caspa-catalog.md
    migration-v0.3.md
    migration-v0.31.md
    resource-references.md
    behavioral-profile.md
    migration-v0.32.md
  CHANGELOG.md
  reference/
    validate.py
    resources.py
    paseo_preview.py
    behavioral.py
  SPEC-v0.2.md
  SPEC-v0.3.md
  SPEC-v0.31.md
```

---

## Status

**v0.32 — behavioural intelligence**

Optional embedded behavioural profiles document model/configuration-specific interview predictions, controlled benchmark findings, evidence-backed advisory management recommendations and versioned history. [Migration](docs/migration-v0.32.md) is additive. The standard interview and six example profiles are included. No experimentation, policy application, prompt injection or runtime permissions are implied.

**v0.31 — portable resource references**

v0.31 extends v0.3 with content-verified resource declarations for multiple approved retrieval endpoints, cloud storage, decentralized sources and multi-file manifests. [Migration](docs/migration-v0.31.md) is additive. The older v0.3 schemas and examples remain available. No resource downloader or native transport integration is implemented.

The original portable contract and optional cryptographic profile are preserved. v0.3 adds:

- Named execution profiles that distinguish compilation from judgment without duplicating identity or persona.
- Content-pinned external skills and explicitly scoped memory references, including catalogue capability memory.
- [Paseo compatibility](docs/paseo-compatibility.md) as an optional first reference target; the offline projection is not a runtime adapter.
- [CASPA catalogue proposal](docs/caspa-catalog.md) for capability discovery, tailoring and evaluated reuse.
- Standalone structural schemas, semantic checks, a version-only migration helper, and regression tests. See [migration](docs/migration-v0.3.md).

```sh
python -m pip install jsonschema
python -m unittest discover -s tests -v
python -m reference.validate examples/v0.32/tailpack-behavioral-profile.json
python -m reference.validate examples/v0.32/tailpack-resources.json
python -m reference.validate examples/v0.31/fixtures/model-manifest.json
```

The schemas validate document shape and selected legacy fields, not every underdefined legacy block or runtime guarantee. The reference tools make no network calls, do not fetch external skills, and cannot activate agents. No real Paseo launch, memory backend, signing service or CASPA registry integration is included. [Original v0.2 spec](SPEC-v0.2.md).

---

## Contributing

Early-stage spec — clarity beats cleverness. If something is confusing, that's a bug.

---

## License

Licensed under the Apache License, Version 2.0. See [LICENSE](LICENSE) for details.
