# Operational Metadata Framework Specification v2.0

**Status:** Ratified  
**Ratification date:** 2026-12-16  
**Schema version:** `2.0`

OMD 2.0 is the current major version. It carries over OMD 1.1, including self-service custom tags, with two breaking changes: `metadata.business.business-unit` is optional and `metadata.business.market` is removed. [OMD 1.0](omd-v1.md) and [OMD 1.1](omd-v1.1.md) remain published and unchanged. Section 13 describes how to migrate.

## 1. Purpose

OMD defines a portable operational metadata contract for identifying, owning, costing, provisioning, locating, and operating cloud workloads.

The contract consists of:

- A repository-owned `omd.yaml` manifest.
- A centrally governed organization namespace.
- Controlled use-case namespaces and attributes.
- An optional, team-defined custom-tag map.
- A deterministic transformation from manifest metadata to platform-specific key-value metadata.
- A JSON Schema for structural validation.

The detailed meaning and governance of each attribute are defined in [the 2.0 tag reference](tag-reference-v2.md).

## 2. Normative language

The terms **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** describe conformance requirements.

## 3. Manifest location and format

Each manifest MUST describe exactly one workload in one deployment environment. Single-target repositories MUST use root-level `omd.yaml` unless an alternative organization-wide convention applies. Multi-target repositories MAY use multiple complete manifests in a consistent organization-approved layout.

Producers MUST select exactly one manifest for the independently configured workload/environment target, validate it, and verify `metadata.deployment.environment` matches that target. Missing, ambiguous or mismatched selections MUST stop deployment. Never merge manifests or fall back to another environment.

The file MUST be valid YAML and MUST conform to [`schema/v2/omd.schema.json`](../schema/v2/omd.schema.json).

The document root MUST contain `schema-version` and `metadata`, and MAY contain `custom-tags`:

```yaml
schema-version: "2.0"
metadata: {}
custom-tags: {}
```

`schema-version` MUST be the quoted string `"2.0"`. Unknown root properties, use-case namespaces, and attributes MUST be rejected. Duplicate YAML keys MUST be rejected.

## 4. Organization namespace

Generated platform keys use this fully qualified form:

```text
<organization>:<use-case>:<attribute>
```

The organization namespace:

- MUST be centrally configured by the adopting organization.
- MUST NOT be selected independently by application teams.
- MUST use lowercase letters, digits, and hyphens.
- MUST begin and end with a letter or digit.
- Identifies the authority governing the schema; it does not identify a business unit, subsidiary, product, or legal entity.

The organization namespace is intentionally omitted from `omd.yaml`. Platform integrations MUST supply it from centrally controlled configuration.

## 5. Use-case namespaces

OMD 2.0 permits exactly seven use-case namespaces in `metadata`:

| Namespace | Purpose |
| --- | --- |
| `business` | Business portfolio context |
| `workload` | Technical workload identity, composition and accountable ownership |
| `deployment` | Software-development lifecycle placement |
| `operations` | Operational characteristics and failure impact |
| `cost` | Financial attribution and budgeting |
| `provisioning` | Resource lifecycle-management mechanism |
| `source` | Authoritative source location |

Application teams MUST NOT create additional namespaces under schema version `2.0`. The `custom` namespace is reserved for the custom tags defined in section 7.

## 6. Required, conditional and optional attributes

### 6.1 Required attributes

Every manifest MUST provide:

| Manifest path | Generated attribute |
| --- | --- |
| `metadata.business.product` | `business:product` |
| `metadata.workload.application` | `workload:application` |
| `metadata.workload.service` | `workload:service` |
| `metadata.deployment.environment` | `deployment:environment` |
| `metadata.workload.owner` | `workload:owner` |
| `metadata.operations.criticality` | `operations:criticality` |
| `metadata.cost.cost-center` | `cost:cost-center` |
| `metadata.provisioning.managed-by` | `provisioning:managed-by` |
| `metadata.source.repository` | `source:repository` |

`metadata.workload.owner` MUST identify the accountable team, independent of hosting, support responsibilities or organizational hierarchy.

### 6.2 Conditional attributes

| Manifest path | Requirement |
| --- | --- |
| `metadata.source.path` | MUST be provided when the repository contains more than one application or service. It MAY be omitted when the repository root represents the workload. |

This condition requires organizational context and therefore cannot be fully inferred by the JSON Schema alone.

### 6.3 Optional attributes

| Manifest path | Generated attribute | Requirement |
| --- | --- | --- |
| `metadata.business.business-unit` | `business:business-unit` | MAY be provided. When provided, it MUST be the value from the authoritative organizational catalog. It SHOULD be omitted when the repository owner does not know that value; producers and integrations MUST NOT infer or invent it. |

An omitted optional attribute produces no generated metadata. Finance or FinOps teams can use the required attributes, such as `workload:owner`, to find the accountable team and ask it to add the catalog value.

## 7. Custom tags

`custom-tags` is an optional root-level flat mapping for team-defined tags. Omission and an empty map produce no additional tags.

```yaml
custom-tags:
  feature: stock-alerts
  release-track: canary
```

Teams choose keys and meanings without central review. Keys MUST start with a lowercase ASCII letter and use lowercase letters, digits and single internal hyphens. Values MUST be nonblank single-line strings without tabs; quote numbers, dates and boolean-like strings. Duplicate keys, nulls and nested structures are invalid. Never include secrets, personal information or sensitive data.

The same custom key may have different meanings across workloads. Custom tags do not automatically enter telemetry, establish entitlements or change the governed vocabulary.

## 8. Controlled values

### 8.1 Environment

`metadata.deployment.environment` MUST be one of:

```text
sandbox
dev
test
stage
prod
```

### 8.2 Criticality

`metadata.operations.criticality` MUST be one of:

```text
tier-1
tier-2
tier-3
tier-4
```

### 8.3 Provisioning mechanism

`metadata.provisioning.managed-by` MUST be one of:

```text
terraform
opentofu
cloudformation
cdk
pulumi
serverless-framework
manual
aws-managed
```

### 8.4 Organization-controlled catalogs

The following values MUST use stable identifiers from authoritative organizational catalogs where those catalogs exist:

```text
business-unit
product
application
service
owner
cost-center
```

JSON Schema validates their syntax. Pipeline or catalog integrations SHOULD validate their organizational meaning and allowed combinations.

## 9. Value conventions

Identifier values MUST:

- Be non-empty strings.
- Use lowercase letters and digits.
- Use hyphens to separate words.
- Begin and end with a letter or digit.
- Represent one value rather than a comma-separated list.
- Exclude secrets, credentials, personally identifiable information, and sensitive business data.

`source.repository` MUST use a stable `organization/repository` identifier.

`source.path`, when present, MUST be a repository-relative path and MUST NOT contain a URL, branch, commit hash, absolute path, or trailing slash.

## 10. Deterministic transformation

An integration MUST transform each `metadata` leaf using:

```text
<organization>:<use-case>:<attribute> = <value>
```

and each `custom-tags` entry using:

```text
<organization>:custom:<key> = <value>
```

Given:

```yaml
metadata:
  provisioning:
    managed-by: terraform
custom-tags:
  feature: stock-alerts
```

and organization namespace `sodapopco`, the generated metadata is:

```text
sodapopco:provisioning:managed-by = terraform
sodapopco:custom:feature = stock-alerts
```

The transformation MUST preserve the manifest value exactly after validation. Integrations MUST NOT silently rename attributes, invent values, or discard required metadata. No team may supply a fully qualified key.

Integrations apply custom tags as workload-wide defaults alongside governed tags on supported resources; resource-specific tags stay in IaC. Integrations MUST reject conflicting values and check the final combined tags against target-specific limits before deployment. They MUST NOT silently truncate or drop tags. Structural validation alone cannot check resource limits.

Platform-specific constraints MAY require a reversible encoding of the fully qualified key. Any such mapping MUST be documented by that integration.

## 11. Conformance

### 11.1 Manifest conformance

An OMD 2.0 manifest is conforming when it:

1. Declares `schema-version: "2.0"`.
2. Passes the OMD 2.0 JSON Schema.
3. Satisfies the contextual requirement for `source.path`.
4. Uses valid identifiers from applicable organizational catalogs.

### 11.2 Producer conformance

A conforming producer MUST:

1. Validate the manifest before deployment.
2. Fail on unknown keys, missing required values, and invalid controlled values.
3. Generate fully qualified metadata deterministically.
4. Report validation errors clearly enough for a repository owner to correct them.

### 11.3 Platform integration conformance

A conforming platform integration MUST:

1. Use a centrally controlled organization namespace.
2. Apply all generated metadata supported by the target platform.
3. Document platform limitations and resource types requiring special handling.
4. Avoid claiming coverage for resources to which metadata was not applied.
5. Handle resources without the optional `business:business-unit` tag.

A platform integration SHOULD expose the same OMD identity in infrastructure tags, workload metadata, and telemetry when the target systems support it.

## 12. Versioning

`schema-version` identifies the contract against which a manifest is validated.

- A breaking change to required fields, paths, meanings, or controlled values requires a new major schema version.
- A backward-compatible optional capability may be introduced in a later minor version.
- Editorial clarifications that do not change validation or meaning may update the documentation without changing `schema-version`.
- The contract major version always equals the major version of the framework release that ships it. A contract change ships in a release with the same major and minor version; for example, contract `2.1` first ships in release `v2.1.0`. A release without a contract change keeps the current contract version, and its release notes say so.
- Published contract versions, their specifications and their schemas are never changed in place.

Consumers MUST select the schema matching the declared version exactly and MUST NOT silently interpret an unsupported version as another version.

## 13. Migrating from 1.x

OMD 1.0 and 1.1 manifests remain valid against their own schemas, so workloads can migrate one at a time. Upgrade validators and integrations before migrating manifests; tools built for 1.x reject `"2.0"` by design.

To migrate a manifest:

1. Set `schema-version: "2.0"`.
2. Remove `metadata.business.market`. A team that still needs it can set it as a custom tag, such as `market`, which produces `<organization>:custom:market`.
3. Keep `metadata.business.business-unit` when the catalog value is known; otherwise remove it.
4. Keep any 1.1 `custom-tags` unchanged.

Tag consumers, such as cost reports, dashboards and policies, MUST handle resources without `business:business-unit` and MUST NOT expect `business:market`.

## 14. Reference manifest

```yaml
schema-version: "2.0"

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

custom-tags:
  feature: stock-alerts
```

## 15. Ratification

OMD 2.0 was ratified with maintainer approval on 2026-12-16 ([ADR-025](../context/decisions.md), [ADR-026](../context/decisions.md)). Future changes MUST follow the versioning rules in this specification.
