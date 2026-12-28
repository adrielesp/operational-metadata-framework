# Agent instructions — Operational Metadata Framework

## Start here

This repository develops a portable, governed operational metadata contract (OMD), not merely an AWS tagging collection. Read these files before changing the framework:

1. [Project context](context/project-context.md) — purpose, scope, and terminology.
2. [Design principles](context/design-principles.md) — constraints and implementation philosophy.
3. [Decision record](context/decisions.md) — established decisions and rationale.
4. [Roadmap](context/roadmap.md) — current status and next steps.

For normative behavior, read [OMD 2.0](specification/omd-v2.md), its [tag reference](specification/tag-reference-v2.md), and [JSON Schema](schema/v2/omd.schema.json). OMD 1.0 and 1.1 remain supported; see the versions table in [README.md](README.md#versions). These project files take precedence over summaries and older skill copies. If normative documentation and schema disagree, report the discrepancy before changing behavior.

## Development rules

- Never change a published contract (1.0, 1.1 or 2.0) in place. A contract change needs maintainer approval and a new version: a major version for breaking changes, a minor version for compatible additions. The contract major always matches the release major (ADR-026). Raise the version impact on consumers before starting work.
- Keep one complete `omd.yaml` per workload/environment target. Resolve exactly one manifest using the approved layout; verify the environment against independent deployment configuration and stop on missing, ambiguous or mismatched selection. Do not require duplicate manually maintained tag maps.
- Validate manifests before deriving metadata or deploying. Reject unknown keys, invalid values and duplicate YAML mapping keys; distinguish structural, contextual and catalog validation.
- Supply the organization namespace from centrally controlled configuration. Do not invent real ownership, financial identifiers, criticality or catalog entries.
- Keep integrations small, composable, testable and platform-specific. Verify provider constraints and document unsupported resource types, inheritance and propagation.
- Never treat a tag as proof of ownership, provisioning, compliance or authorization. Do not perform live deployments, policy changes, or destructive actions without explicit authorization.
- Use the existing OMD skill when available for manifest authoring, validation and integration. Do not require an agent-specific skill to understand or develop this repository.
- For OMD-governed IaC work, follow [the bundled skill](skills/omd/SKILL.md) and its applicable framework reference before editing or reviewing. Reuse or draft the manifest as appropriate, resolve unambiguous errors, ask for missing facts and verify coverage; keep reviews read-only.
- Name every CI job `OMD <what is protected> <kind of check>`, for example `OMD Terraform example tests` (ADR-027). Keep names unique across workflows and free of versions. Name the thing protected, not the tool that checks it. Treat a job name as a stable identifier: get maintainer approval before renaming one, because rulesets match checks by job name.
- Keep shared workflow instructions in SKILL.md and platform guidance in linked reference files. Maintain the skill as a centrally versioned bundle; do not rely on local skill integrity for enforcement.

## Change workflow

1. Inspect relevant files and current tests; preserve unrelated changes.
2. Identify affected contract, implementation, documentation and consumers.
3. Make the smallest justified change and add positive and negative regression tests.
4. Run relevant checks and report actual results, limitations and any unverified assumptions.
5. Maintain context in the same change: update decisions for architectural choices, roadmap for milestone changes, principles for new durable constraints, and this file for changed agent instructions. Update the spec, schema, examples and skill together when an approved contract change requires it.

Use concise Markdown, explicit examples, and evidence-backed technical claims. Do not mark planned work as complete. 
## Metadata privacy

- Never include secrets, credentials, personally identifiable information, or sensitive business data in OMD metadata.
- Use fictional organizational identifiers and configurations in illustrative examples and test fixtures. Legitimate internal operational metadata may be used in appropriately secured adopter repositories and systems.
- Flag suspected sensitive information without reproducing its values.

For 1.1 read specification/omd-v1.1.md and schema/v1.1/omd.schema.json; for 1.0, specification/omd-v1.md and schema/v1/omd.schema.json. Preserve strict 1.0 validation. Allow team-defined keys only under root custom-tags in 2.0 and 1.1; never require per-key approval or add them to telemetry automatically.
