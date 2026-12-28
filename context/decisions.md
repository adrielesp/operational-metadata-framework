# Architectural decisions

This is the initial consolidated decision record. Status describes project decisions, not claims that every integration has been implemented.

| ID | Status | Decision and rationale |
|---|---|---|
| ADR-001 | Accepted | Use a governed, intent-first metadata framework rather than a generic AWS tag checklist. This supports ownership, operations, cost and future telemetry. |
| ADR-002 | Accepted | Use three-part keys: organization, controlled use-case, attribute. The organization identifies schema authority, not a business unit or acquisition. The use-case namespace disambiguates purpose; teams cannot invent namespaces. |
| ADR-003 | Accepted | Store nested use-case groups in repository-owned `omd.yaml`, omit the company prefix, and supply it centrally at integration time. Flatten dynamically without per-attribute Terraform mappings. |
| ADR-004 | Accepted | Keep business unit and product as distinct fields. A unit is organizational context; a product is the supported offering. Keep application and service distinct as technical workload and deployable component. |
| ADR-005 | Superseded by ADR-022 | Use `operations:owner-team` for the accountable engineering or operations team. Do not use personal contact tags or interpret ownership as the latest deployment actor. |
| ADR-006 | Accepted | Keep cost center distinct from owner team and business unit. It is a finance-controlled identifier for initial attribution; shared costs may subsequently be allocated through usage. |
| ADR-007 | Accepted | Use `deployment:environment` for lifecycle stage and conditional `business:market` for commercial/geographic scope. Do not duplicate native AWS region, account or AZ attributes by default. The market part applies to OMD 1.x only; OMD 2.0 removes market (ADR-025). |
| ADR-008 | Accepted | Use criticality tiers `tier-1` through `tier-4` for stable business impact, separate from incident severity. Evaluate environment and criticality together; include downstream blast radius for shared services. |
| ADR-009 | Accepted | Use `provisioning:managed-by` for current lifecycle authority, not creation history. Include Terraform, OpenTofu, CloudFormation, CDK, Pulumi, Serverless Framework, manual and AWS-managed in the controlled vocabulary. |
| ADR-010 | Accepted | Use `source:repository` and conditional `source:path`, not IaC-specific or Git-specific names. Repositories may contain application and infrastructure code. Use a stable organization/repository slug; path identifies the service within a multi-service repository. |
| ADR-011 | Accepted | Defer security/data classification until SecOps owns the definitions, review process and rollout. Avoid creating false assurance or blocking baseline adoption. |
| ADR-012 | Accepted | Allocate genuinely shared services through workload metadata and measured usage (CPU, memory, log volume, requests, etc.), not multi-valued resource tags. |
| ADR-013 | Accepted | Use JSON Schema Draft 2020-12 as initial validation; introduce check-jsonschema before broader Checkov/ASH or AWS Labs DevSecOps controls. |
| ADR-014 | Accepted | Start with provider default tags where supported; centrally implemented modules or integrations handle resource-specific formats and propagation. Provider defaults alone are not enforcement. |
| ADR-015 | Accepted | Prioritize EKS for workload metadata integration; document platform constraints and expand to ECS/EC2 later. |
| ADR-016 | Ratified | OMD v1.0 was ratified on 2026-11-04. Maintain exact contract semantics; changes require explicit versioning and maintainer approval. |
| ADR-017 | Accepted | Repository name: operational-metadata-framework. Apache-2.0 is the intended license; verify actual license file before release. |
| ADR-018 | Accepted | Maintain portable repository context using AGENTS.md and focused supporting files. The OMD agent skill complements, but does not supersede, repository documentation. |
| ADR-019 | Accepted | Automatically invoke OMD guidance for governed IaC work where supported. Reuse or draft the manifest, correct unambiguous errors, prompt for unknown facts, and preserve read-only review scope. |
| ADR-020 | Accepted | Keep one concise SKILL.md with separate references for Terraform/OpenTofu, CDK, CloudFormation, Pulumi, Serverless Framework, Kubernetes and OpenTelemetry. Distribute versioned bundles centrally; local copies are not an enforcement boundary. |
| ADR-021 | Accepted | Independently enforce manifest and effective-tag checks in centrally controlled CI; evaluate AWS Organizations tag policies and scoped SCPs for supported deployment APIs. Pilot before enforcing broadly. |
| ADR-022 | Accepted (2026-12-10) | Replace the required ownership field with `workload:owner`, a stable accountable team identifier independent of hosting, support team or organizational hierarchy. This is a breaking correction before initial public release; retain v1.0 for this pre-release amendment. Migrate existing manifests and tag consumers rather than accepting both keys. |
| ADR-023 | Accepted | OMD 1.1 adds self-service root `custom-tags` mapped to the reserved custom namespace. Preserve closed metadata and 1.0 behavior, avoid per-key review and exclude extensions from default telemetry. |
| ADR-024 | Accepted (2026-12-11) | Allow complete manifests per workload/environment in an organization-approved layout; require explicit selection and independent environment matching. No inheritance or schema changes; preserve root-level single-target support. |
| ADR-025 | Accepted (2026-12-16) | OMD 2.0 makes `business:business-unit` optional and removes `business:market`; everything else, including 1.1 custom tags, carries over. Developers often do not know the business-unit catalog value and would invent it; Finance and FinOps teams can find the accountable team through `workload:owner` and add it. Market's condition cannot be checked by schema or tooling and overlaps with account and region; teams can use a custom tag, and it may return as a governed optional field in a later minor version. Both changes break consumers, so they ship as a new major contract; 1.0 and 1.1 stay unchanged. Alternative rejected: amending 1.0 and 1.1 in place, which changed published contracts under the same version. |
| ADR-026 | Accepted (2026-12-16) | The contract major version always equals the framework release major version (v2.x releases ship OMD 2.x). A contract change ships in a release with the same major and minor version; a release without a contract change keeps the current contract version and says so in its notes. Published specifications and schemas are never changed in place; corrections ship as a new version. Each version keeps its own specification, schema and tests. Alternative rejected: always matching major.minor, which would publish identical contracts under new numbers. |
| ADR-027 | Accepted (2026-12-28) | Name every CI job `OMD <what is protected> <kind of check>`, unique across workflows and without versions. Rulesets match required checks by job name, not workflow, so a rename blocks merges until the ruleset changes and a duplicate name gives an ambiguous result. Name the thing protected rather than the tool, so replacing a tool does not force a rename; Terraform appears where it is the thing being tested. Alternative rejected: generic names such as `Python tests`, which do not say what they protect and are easy to duplicate. |

## Shared cloud rendering (2026-12-15)

Use an explicit target after structural validation so each OMD version (1.0, 1.1 and 2.0) can retain its portable contract. Keep flattening available to existing consumers. Use the same AWS renderer locally and in CI. For future GCP labels, join the three segments with hyphens and reject collisions. Resource integrations must check the final merged set.

## Recording future decisions

Assign the next identifier. Record date, status (proposed, accepted, superseded or rejected), context, decision, alternatives, consequences, and affected contract/version. Preserve superseded entries and link their replacements. Do not present an unapproved proposal as accepted.
