# Project context

Last reviewed: 2026-12-16

## Purpose

The Operational Metadata Framework (OMD) is a vendor-neutral framework intended for open-source distribution under the Apache License 2.0. The repository name is `operational-metadata-framework`.

Inspired by Warner Bros. Discovery's operational metadata approach described in [The Frugal Architect](https://www.thefrugalarchitect.com/architects/tom-leaman-warner-bros-discovery.html), OMD establishes a common vocabulary for resource ownership, workload identity, provisioning, deployment environment, business impact, cost allocation and source discovery.

The motivation is practical: an engineer should be able to identify a workload, find its accountable team and authoritative code, assess failure impact, and establish financial attribution without reconstructing those facts from inconsistent resource names or spreadsheets.

## Scope and architecture

OMD defines a common operational identity across infrastructure, telemetry and financial attribution. Tagging is one consumer. Supply selected stable identity fields to instrumented workloads via OpenTelemetry's OTEL_RESOURCE_ATTRIBUTES; keep request details on events and join measured usage to costs separately.

Each workload/environment target has one canonical repository-owned `omd.yaml`, selected explicitly using the organization-approved layout. Structural validation happens before any platform transformation. An integration supplies the permanent company namespace and flattens nested metadata into fully qualified keys of the form `<organization>:<use-case>:<attribute>`.

The same validated values can be adapted to AWS resource tags, Kubernetes labels and annotations, and telemetry resource attributes. Platform mappings may differ in representation but must preserve semantic identity. Cost and operational usage records can later use this identity to attribute resource consumption.

The current contract is OMD 2.0 (2026-12-16). It defines seven namespaces, nine required fields, one context-dependent field (`source.path`), one optional field (`business.business-unit`) and optional team-defined custom tags. OMD 1.0 (2026-11-04; pre-release ownership amendment 2026-12-10) and 1.1 remain supported and unchanged; they require business unit and define the conditional `business.market`. The contract major version always matches the release major version. Workload ownership is independent of hosting and organizational hierarchy. Do not rely on historical tag-key proposals. The authoritative details live in the specification, tag reference and schema.

## Intended consumers

- Developers: maintain one manifest, not repeated tag definitions.
- Platform engineering: validate metadata and implement integrations and guardrails.
- Operations and SRE: locate ownership, source and criticality.
- Finance and FinOps: allocate costs and investigate spend by workload and portfolio.
- SecOps: later introduce governed security metadata in coordination with service teams.

## Boundaries

OMD does not implement data classification, access-control policy, service catalogs, shared-service metering, or a complete DevSecOps stack. These are future extensions or integration work, not current contractual promises. EKS is the first workload-platform target; ECS and EC2 may follow.

## Source of truth

- [Normative OMD 2.0 contract](../specification/omd-v2.md)
- [Human-readable 2.0 tag reference](../specification/tag-reference-v2.md)
- [Machine-readable 2.0 schema](../schema/v2/omd.schema.json)
- [Minimal valid manifest](../examples/minimal/omd.yaml)

The [portable OMD agent skill](../skills/omd/SKILL.md) is a companion implementation aid. The repository contract remains authoritative. The skill routes IaC changes and reviews to framework-specific references, reuses or drafts workload manifests, validates them and prompts for unresolved facts. Centrally managed skill distribution reduces duplication; independent CI and future AWS-side controls provide enforcement.

Older contracts: [OMD 1.0](../specification/omd-v1.md) with [schema/v1](../schema/v1/omd.schema.json), and [OMD 1.1](../specification/omd-v1.1.md), which added `custom-tags`, with [schema/v1.1](../schema/v1.1/omd.schema.json). Their [tag reference](../specification/tag-reference.md) is frozen with them. Select a schema only by the manifest's exact version.
