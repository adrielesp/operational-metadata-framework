# Operational Metadata Framework

A governed operational metadata framework for consistently identifying, owning, costing, provisioning, and observing cloud workloads.

## Why this exists

Tagging strategies often begin with a conventional list of keys instead of the questions people actually need to answer. This project starts with operational intent:

- What does this resource support?
- Which team is accountable for it?
- How is it managed?
- Where can its authoritative source be found?
- Where is it deployed in the development lifecycle?
- What is the business impact if it fails?
- Which part of the business does it support?
- Which budget should receive its cost?
- Where should an engineer start when troubleshooting it?

Every baseline tag must answer at least one practical operational, financial, or governance question.

## Tag-key convention

OMD version 1 uses a three-part, fully qualified tag key:

```text
<organization>:<use-case>:<attribute>
```

Example:

```text
sodapopco:provisioning:managed-by = terraform
```

| Segment        | Meaning                                           |
| -------------- | ------------------------------------------------- |
| `organization` | Enterprise authority governing the schema         |
| `use-case`     | Controlled functional purpose and governance area |
| `attribute`    | Specific fact recorded about the resource         |

OMD governs the baseline namespaces, keys, and values. In v1.1, teams can define their own keys in the reserved `custom` namespace without central registration or approval.

## Approved version 1 use-case namespaces

| Namespace      | Purpose                                               |
| -------------- | ----------------------------------------------------- |
| `business`     | Business portfolio context                            |
| `workload`     | Technical workload identity and accountable ownership |
| `deployment`   | Development lifecycle placement                       |
| `operations`   | Operational characteristics and failure impact        |
| `cost`         | Financial attribution                                 |
| `provisioning` | Resource lifecycle-management mechanism               |
| `source`       | Authoritative source location                         |

## Version 1 baseline

```text
org:business:business-unit      # optional
org:business:product
org:workload:application
org:workload:service
org:deployment:environment
org:workload:owner
org:cost:cost-center
org:operations:criticality
org:provisioning:managed-by
org:source:repository
org:source:path                 # conditional
```

`org` is a placeholder for the permanent company namespace.

The corresponding repository manifest groups attributes beneath their controlled use-case namespaces:

```yaml
schema-version: "1.0"

metadata:
  business:
    business-unit: digital-commerce
    product: ecommerce-checkout

  workload:
    application: order-platform
    service: inventory-monitor
    owner: inventory-engineering

  deployment:
    environment: prod

  operations:
    criticality: tier-2

  cost:
    cost-center: cc-1042

  provisioning:
    managed-by: terraform

  source:
    repository: applications/order-platform
    path: services/inventory-monitor
```

## Self-service custom tags in OMD v1.1

OMD v1.1 adds the optional root-level `custom-tags` map. Existing v1.0 manifests remain valid with the v1.0 schema. To opt in, update your validators and IaC integrations to support v1.1, then set `schema-version: "1.1"` and add `custom-tags` alongside the existing `metadata` block.

For example, add this block at the root of a complete v1.1 manifest:

```yaml
custom-tags:
  feature: stock-alerts
  release-track: canary
```

With `sodapopco` as the configured organization prefix, these become `sodapopco:custom:feature=stock-alerts` and `sodapopco:custom:release-track=canary`.

- Use lowercase keys that start with a letter and contain only ASCII letters, digits, and single internal hyphens. Values must be nonblank, single-line strings without tabs. Quote values that YAML could interpret as numbers, dates, or booleans.
- Apply custom tags as workload-wide defaults on supported resources. Keep resource-specific tags in IaC. Omit the map or use an empty map when no custom tags are needed.
- Check the combined tags for conflicting values and platform-specific limits before deployment. Custom tags are excluded from automatic telemetry export.

## Documentation

- [OMD v1.0 specification](specification/omd-v1.md) — normative contract and conformance requirements
- [Tag reference](specification/tag-reference.md) — intent, definitions, controlled values, examples, and governance
- [OMD v1.0 JSON Schema](schema/v1/omd.schema.json) — machine-readable validation contract
- [OMD v1.1 JSON Schema](schema/v1.1/omd.schema.json) — validation contract for the custom-tag extension
- [Custom tags example](examples/custom-tags/omd.yaml) — complete v1.1 manifest
- [Minimal manifest](examples/minimal/omd.yaml) — smallest conforming example

## Development context

This repository maintains portable, version-controlled context for human contributors and coding agents. Start with [AGENTS.md](AGENTS.md), which explains development conventions, validation requirements, and how to maintain the project context.

| Document                                          | Purpose                                                        |
| ------------------------------------------------- | -------------------------------------------------------------- |
| [Project context](context/project-context.md)     | Vision, scope, architecture, and intended consumers            |
| [Design principles](context/design-principles.md) | Architectural constraints and engineering philosophy           |
| [Decision record](context/decisions.md)           | Established decisions, rationale, and future decision history  |
| [Roadmap](context/roadmap.md)                     | Completed milestones, next priorities, and acceptance criteria |

These files enable contributors and agents to resume development without relying on conversation history. Keep them current when material decisions, constraints, or milestones change. The normative specification and JSON Schema remain authoritative for OMD conformance.

## Agent-assisted adoption

The portable [OMD v1 skill](skills/omd-v1/SKILL.md) complements this context. In OMD-governed workloads, agents supporting skills should use it automatically for IaC creation, modification and review, without an explicit tagging request.

1. Locate an existing workload/environment manifest or draft one if missing during implementation.
2. Validate and repair unambiguous errors; ask for unresolved facts instead of inventing values. Reviews remain read-only.
3. Derive tags from the validated manifest and centrally configured organization prefix.
4. Read the relevant guide, integrate metadata and verify planned or rendered coverage without deploying.

| Integration          | Agent reference                                                             |
| -------------------- | --------------------------------------------------------------------------- |
| Terraform / OpenTofu | [terraform.md](skills/omd-v1/references/terraform.md)                       |
| AWS CDK              | [cdk.md](skills/omd-v1/references/cdk.md)                                   |
| AWS CloudFormation   | [cloudformation.md](skills/omd-v1/references/cloudformation.md)             |
| Pulumi               | [pulumi.md](skills/omd-v1/references/pulumi.md)                             |
| Serverless Framework | [serverless-framework.md](skills/omd-v1/references/serverless-framework.md) |
| Kubernetes / EKS     | [kubernetes.md](skills/omd-v1/references/kubernetes.md)                     |
| OpenTelemetry        | [opentelemetry.md](skills/omd-v1/references/opentelemetry.md)               |

Distribute approved, versioned skill bundles centrally through supported agent installation or managed device tooling. Teams maintain their workload's `omd.yaml`, not independent copies of the rules. Local skill copies are guidance, not a security boundary. Centrally controlled CI checks must independently validate manifests and effective tags; AWS Organizations tag policies and targeted SCPs are planned complementary controls, subject to resource and API support. The skill is optional and does not grant deployment authority.

## Metadata privacy

Never include secrets, credentials, personally identifiable information, or sensitive business data in OMD metadata. Illustrative examples and test fixtures use fictional organizational identifiers and configurations. Adopting organizations may use legitimate internal operational metadata in appropriately secured repositories and systems.

## Project status

OMD v1.0 was ratified on November 4, 2026. The pre-release contract was amended on December 10, 2026 to use workload ownership. Manifests using the former ownership field must migrate before validation. A second pre-release amendment on December 16, 2026 made business unit optional and removed market; manifests that set `market` must remove it. OMD v1.1 adds self-service custom tags as an opt-in extension. The skill ships implementation guidance, not tested production integrations. Executable IaC examples, telemetry enrichment and pipeline controls will be added incrementally.

## License

This project is intended to use the Apache License 2.0 before public release.

## Adding or changing a governed OMD attribute

- [ ] **Explain the need.** Name the question the attribute answers and who will use the answer. Check the [tag reference](specification/tag-reference.md) for an existing field before proposing another.
- [ ] **Define the rule.** Specify the namespace, key, allowed values, and whether the field is required, optional, or required under a stated condition. Document its meaning in the tag reference and its requirements in the [specification](specification/omd-v1.md). Distinguish what the schema can check from what needs workload or catalog context.
- [ ] **Plan compatibility and rollout.** Obtain maintainer approval for the versioned change. A new required field needs a major version because existing manifests omit it. A compatible optional addition may use a minor version, but older validators reject unknown keys: update consumers to support the new version before workloads emit the field.
- [ ] **Update the artifacts together.** Update the versioned schema, examples, and the skill’s bundled specification and schema. Change the skill instructions only if the agent workflow changes. Keep optional fields out of the minimal example; show them in the complete fixture.
- [ ] **Verify the intended behavior.** Add a passing case and a failing case for each new rule. If a field is optional, verify that omission still passes. Run `pytest -v` and review the contract, schema, and tests in the same pull request.

## Run schema regression tests

From the repository root, create and activate a Python virtual environment. With pip 25.1 or newer, run `python -m pip install --group test`, then `pytest -v`. The suite checks the published examples and the fixtures in `tests/fixtures` against both schemas. Each negative fixture breaks one rule, and the suite checks the rule that reports it. It covers all seven namespaces, both conditional fields, identifier and path boundaries, malformed YAML and duplicate keys. The suite also runs [check-jsonschema](https://github.com/python-jsonschema/check-jsonschema) and requires it to agree with the Python validator. To validate a manifest directly:

```sh
check-jsonschema --schemafile schema/v1/omd.schema.json omd.yaml
```

Use `schema/v1.1/omd.schema.json` for a `1.1` manifest. check-jsonschema rejects duplicate YAML keys. Catalog membership and contextual requirements, such as when `source.path` is required, need separate checks.