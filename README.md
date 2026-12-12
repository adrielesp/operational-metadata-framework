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

| Segment | Meaning |
| --- | --- |
| `organization` | Enterprise authority governing the schema |
| `use-case` | Controlled functional purpose and governance area |
| `attribute` | Specific fact recorded about the resource |

Use-case namespaces are centrally controlled. Application teams select approved keys and values; they do not create new namespaces independently.

## Approved version 1 use-case namespaces

| Namespace | Purpose |
| --- | --- |
| `business` | Business portfolio and market context |
| `workload` | Technical workload identity and accountable ownership |
| `deployment` | Development lifecycle placement |
| `operations` | Operational characteristics and failure impact |
| `cost` | Financial attribution |
| `provisioning` | Resource lifecycle-management mechanism |
| `source` | Authoritative source location |

## Version 1 baseline

```text
org:business:business-unit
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
org:business:market             # conditional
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

## Documentation

- [OMD v1.0 specification](specification/omd-v1.md) — normative contract and conformance requirements
- [Tag reference](specification/tag-reference.md) — intent, definitions, controlled values, examples, and governance
- [JSON Schema](schema/v1/omd.schema.json) — machine-readable validation contract
- [Minimal manifest](examples/minimal/omd.yaml) — smallest conforming example

## Development context

This repository maintains portable, version-controlled context for human contributors and coding agents. Start with [AGENTS.md](AGENTS.md), which explains development conventions, validation requirements, and how to maintain the project context.

| Document | Purpose |
| --- | --- |
| [Project context](context/project-context.md) | Vision, scope, architecture, and intended consumers |
| [Design principles](context/design-principles.md) | Architectural constraints and engineering philosophy |
| [Decision record](context/decisions.md) | Established decisions, rationale, and future decision history |
| [Roadmap](context/roadmap.md) | Completed milestones, next priorities, and acceptance criteria |

These files enable contributors and agents to resume development without relying on conversation history. Keep them current when material decisions, constraints, or milestones change. The normative specification and JSON Schema remain authoritative for OMD conformance.

## Agent-assisted adoption

The portable [OMD v1 skill](skills/omd-v1/SKILL.md) complements this context. In OMD-governed workloads, agents supporting skills should use it automatically for IaC creation, modification and review, without an explicit tagging request.

1. Locate an existing workload/environment manifest or draft one if missing during implementation.
2. Validate and repair unambiguous errors; ask for unresolved facts instead of inventing values. Reviews remain read-only.
3. Derive tags from the validated manifest and centrally configured organization prefix.
4. Read the relevant guide, integrate metadata and verify planned or rendered coverage without deploying.

| Integration | Agent reference |
| --- | --- |
| Terraform / OpenTofu | [terraform.md](skills/omd-v1/references/terraform.md) |
| AWS CDK | [cdk.md](skills/omd-v1/references/cdk.md) |
| AWS CloudFormation | [cloudformation.md](skills/omd-v1/references/cloudformation.md) |
| Pulumi | [pulumi.md](skills/omd-v1/references/pulumi.md) |
| Serverless Framework | [serverless-framework.md](skills/omd-v1/references/serverless-framework.md) |
| Kubernetes / EKS | [kubernetes.md](skills/omd-v1/references/kubernetes.md) |
| OpenTelemetry | [opentelemetry.md](skills/omd-v1/references/opentelemetry.md) |

Distribute approved, versioned skill bundles centrally through supported agent installation or managed device tooling. Teams maintain their workload's `omd.yaml`, not independent copies of the rules. Local skill copies are guidance, not a security boundary. Centrally controlled CI checks must independently validate manifests and effective tags; AWS Organizations tag policies and targeted SCPs are planned complementary controls, subject to resource and API support. The skill is optional and does not grant deployment authority.

## Metadata privacy

Never include secrets, credentials, personally identifiable information, or sensitive business data in OMD metadata. Illustrative examples and test fixtures use fictional organizational identifiers and configurations. Adopting organizations may use legitimate internal operational metadata in appropriately secured repositories and systems.

## Project status

OMD v1.0 was ratified on November 4, 2026. The pre-release contract was amended on December 10, 2026 to use workload ownership. Older manifests must migrate to the new field before validation. The skill ships implementation guidance, not tested production integrations. Terraform and telemetry examples are available; pipeline controls remain separate.

## License

This project is intended to use the Apache License 2.0 before public release.

## Adding or changing an OMD attribute

- [ ] **Explain the need.** Name the question the attribute answers and who will use the answer. Check the [tag reference](specification/tag-reference.md) for an existing field before proposing another.
- [ ] **Define the rule.** Specify the namespace, key, allowed values, and whether the field is required, optional, or required under a stated condition. Document its meaning in the tag reference and its requirements in the [specification](specification/omd-v1.md). Distinguish what the schema can check from what needs workload or catalog context.
- [ ] **Plan compatibility and rollout.** Obtain maintainer approval for the versioned change. A new required field needs a major version because existing manifests omit it. A compatible optional addition may use a minor version, but older validators reject unknown keys: update consumers to support the new version before workloads emit the field.
- [ ] **Update the artifacts together.** Update the versioned schema, examples, and the skill’s bundled specification and schema. Change the skill instructions only if the agent workflow changes. Keep optional fields out of the minimal example; show them in the complete fixture.
- [ ] **Verify the intended behavior.** Add a passing case and a failing case for each new rule. If a field is optional, verify that omission still passes. Run `pytest -v` and review the contract, schema, and tests in the same pull request.

## Manifest locations and deployment environments

Single-target repositories default to root-level `omd.yaml`. Multi-environment repositories may use a consistent organization-approved layout:

```text
inventory-monitor/
├── src/
└── infrastructure/
    ├── dev/omd.yaml
    ├── stage/omd.yaml
    └── prod/omd.yaml
```

Each manifest is complete and declares its own `deployment.environment`. Agents and pipelines must select exactly one manifest for the workload and independently configured target environment. Reject missing, ambiguous or mismatched selections; never merge or fall back. See the [Terraform example](examples/terraform/README.md).

## Run schema regression tests

See the [AWS tagging and OpenTelemetry example](examples/aws-telemetry/README.md) to follow one manifest into a resource plan and a locally exported span event.

From the repository root, create and activate a Python virtual environment. With pip 25.1 or newer, run `python -m pip install --group test`, then `pytest -v`. The suite checks the published minimal example and single-fault YAML fixtures against the repository schema. Catalog membership and contextual requirements need separate checks.

## Self-service custom tags (OMD 1.1)

Keep existing 1.0 manifests unchanged. To opt in, upgrade the tooling, set `schema-version: "1.1"` and add this beside `metadata`:

```yaml
custom-tags:
  feature: stock-alerts
  release-track: canary
```

Teams can add keys without a schema update or approval. The framework generates `sodapopco:custom:feature` and `sodapopco:custom:release-track` alongside the baseline. Custom tags stay out of automatic telemetry. See the [contract](specification/omd-v1.1.md) and [complete example](examples/custom-tags/omd.yaml).

```sh
check-jsonschema --schemafile schema/v1.1/omd.schema.json examples/custom-tags/omd.yaml
python skills/omd-v1/scripts/omd.py flatten examples/custom-tags/omd.yaml --organization sodapopco
```
