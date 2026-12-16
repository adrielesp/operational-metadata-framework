# Operational Metadata Framework Specification v1.0

**Status:** Ratified  
**Ratification date:** 2026-11-04  
**Schema version:** `1.0`

**Pre-release amendments:**

- 2026-12-10. The required ownership field is `metadata.workload.owner`; its value MUST identify the accountable team, independent of hosting, support responsibilities or organizational hierarchy.
- 2026-12-16. `metadata.business.business-unit` is optional rather than required, and `metadata.business.market` is removed.

## 1. Purpose

OMD v1 defines a portable operational metadata contract for identifying, owning, costing, provisioning, locating, and operating cloud workloads.

The contract consists of:

- A repository-owned `omd.yaml` manifest.
- A centrally governed organization namespace.
- Controlled use-case namespaces and attributes.
- A deterministic transformation from manifest metadata to platform-specific key-value metadata.
- A JSON Schema for structural validation.

The detailed meaning and governance of each attribute are defined in [the tag reference](tag-reference.md).

## 2. Normative language

The terms **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** describe conformance requirements.

## 3. Manifest location and format

Each manifest MUST describe exactly one workload in one deployment environment. Single-target repositories MUST use root-level `omd.yaml` unless an alternative organization-wide convention applies. Multi-target repositories MAY use multiple complete manifests in a consistent organization-approved layout.

Producers MUST select exactly one manifest for the independently configured workload/environment target, validate it, and verify `metadata.deployment.environment` matches that target. Missing, ambiguous or mismatched selections MUST stop deployment. Never merge manifests or fall back to another environment.

The file MUST be valid YAML and MUST conform to [`schema/v1/omd.schema.json`](../schema/v1/omd.schema.json).

The document root MUST contain exactly:

```yaml
schema-version: "1.0"
metadata: {}
```

Unknown root properties, use-case namespaces, and attributes MUST be rejected.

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

OMD v1 permits exactly seven use-case namespaces:

| Namespace | Purpose |
| --- | --- |
| `business` | Business portfolio context |
| `workload` | Technical workload identity, composition and accountable ownership |
| `deployment` | Software-development lifecycle placement |
| `operations` | Operational characteristics and failure impact |
| `cost` | Financial attribution and budgeting |
| `provisioning` | Resource lifecycle-management mechanism |
| `source` | Authoritative source location |

Application teams MUST NOT create additional namespaces under schema version `1.0`.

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

## 7. Controlled values

### 7.1 Environment

`metadata.deployment.environment` MUST be one of:

```text
sandbox
dev
test
stage
prod
```

### 7.2 Criticality

`metadata.operations.criticality` MUST be one of:

```text
tier-1
tier-2
tier-3
tier-4
```

### 7.3 Provisioning mechanism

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

### 7.4 Organization-controlled catalogs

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

## 8. Value conventions

Identifier values MUST:

- Be non-empty strings.
- Use lowercase letters and digits.
- Use hyphens to separate words.
- Begin and end with a letter or digit.
- Represent one value rather than a comma-separated list.
- Exclude secrets, credentials, personally identifiable information, and sensitive business data.

`source.repository` MUST use a stable `organization/repository` identifier.

`source.path`, when present, MUST be a repository-relative path and MUST NOT contain a URL, branch, commit hash, absolute path, or trailing slash.

## 9. Deterministic transformation

An integration MUST transform each manifest leaf using:

```text
<organization>:<use-case>:<attribute> = <value>
```

Given:

```yaml
metadata:
  provisioning:
    managed-by: terraform
```

and organization namespace `sodapopco`, the generated metadata is:

```text
sodapopco:provisioning:managed-by = terraform
```

The transformation MUST preserve the manifest value exactly after validation. Integrations MUST NOT silently rename attributes, invent values, or discard required metadata.

Platform-specific constraints MAY require a reversible encoding of the fully qualified key. Any such mapping MUST be documented by that integration.

## 10. Conformance

### 10.1 Manifest conformance

An OMD v1 manifest is conforming when it:

1. Declares `schema-version: "1.0"`.
2. Passes the OMD v1 JSON Schema.
3. Satisfies the contextual requirement for `source.path`.
4. Uses valid identifiers from applicable organizational catalogs.

### 10.2 Producer conformance

A conforming producer MUST:

1. Validate the manifest before deployment.
2. Fail on unknown keys, missing required values, and invalid controlled values.
3. Generate fully qualified metadata deterministically.
4. Report validation errors clearly enough for a repository owner to correct them.

### 10.3 Platform integration conformance

A conforming platform integration MUST:

1. Use a centrally controlled organization namespace.
2. Apply all generated metadata supported by the target platform.
3. Document platform limitations and resource types requiring special handling.
4. Avoid claiming coverage for resources to which metadata was not applied.

A platform integration SHOULD expose the same OMD identity in infrastructure tags, workload metadata, and telemetry when the target systems support it.

## 11. Versioning

`schema-version` identifies the contract against which a manifest is validated.

- A breaking change to required fields, paths, meanings, or controlled values requires a new major schema version.
- A backward-compatible optional capability may be introduced in a later minor version.
- Editorial clarifications that do not change validation or meaning may update the documentation without changing `schema-version`.

Consumers MUST select the schema matching the declared version and MUST NOT silently interpret an unsupported version as `1.0`.

## 12. Reference manifest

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

## 13. Ratification

OMD v1.0 was initially ratified on 2026-11-04 and amended with maintainer approval on 2026-12-10 before public release: workload ownership replaces the former operations ownership field. This is a breaking pre-release correction; older manifests require migration. A second pre-release amendment on 2026-12-16 made `business.business-unit` optional and removed `business.market`; manifests that set `market` must remove it. After release, versioning rules apply without exception. Future changes MUST follow the versioning rules in this specification.
