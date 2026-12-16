---
name: omd-v1
description: Author, validate, troubleshoot, and integrate OMD 1.0 and 1.1 manifests. Use whenever creating, changing, or reviewing infrastructure as code in an OMD-governed workload, including Terraform, OpenTofu, and AWS CDK, even if tagging is not mentioned or omd.yaml is missing. Also use for Kubernetes metadata, telemetry attributes, FinOps queries, and OMD contract reviews or tests.
---

# OMD v1

Read [the ratified specification](references/omd-v1.md) before making conformance decisions and [the schema](references/omd.schema.json) for machine-enforceable constraints. If the user's project contains a newer explicitly ratified contract, use that version instead; do not silently combine versions.

Use the current pre-release v1.0 amendments: ownership is `metadata.workload.owner`, a stable accountable team identifier. Reject the former ownership path; migrate it only with authorized edits and revalidate. Do not infer ownership from hosting or support teams. `metadata.business.business-unit` is optional and `metadata.business.market` no longer exists; remove `market` from existing manifests only with authorized edits.

For 1.1 read [the extension](references/omd-v1.1.md) and [matching schema](references/omd-1.1.schema.json). Apply validated root custom-tags alongside baseline tags as `<organization>:custom:<key>` without key registration. Never export them automatically to telemetry. Keep 1.0 strict.

## Handle IaC requests

1. Resolve exactly one manifest using the approved location convention and independently configured workload/environment target. Verify its environment matches the target. Stop on ambiguity or mismatch; never fall back or merge manifests. Reuse it if present; never overwrite it with the example. If absent during an implementation request, draft it using the steps below. For review-only requests, report gaps without editing.
2. Validate the manifest and check contextual requirements. Fix only unambiguous errors that preserve meaning. For unresolved values, identify the field and ask a focused question; do not guess. Revalidate after corrections. If validation cannot run, report that separately from an invalid manifest.
3. Only integrate governed and version-supported custom tags from a validated manifest with resolved required facts. Use the same derived map for defaults and direct resource tags; preserve unrelated tags and flag conflicting governed values. Verify effective coverage in the plan or synthesized template, and report unsupported or unverifiable resources.
4. Keep tagging guidance separate from enforcement: CI should independently check the manifest and resulting tags without relying on this skill. An IaC edit is not permission to deploy or change organization policies.

## Create or revise manifests

1. Inspect workload repositories, IaC, deployment configuration, and existing manifests. Determine whether the repository contains one or multiple services.
2. For a new manifest, use [the example manifest](assets/omd.yaml) for structure only. Populate facts from the user, workload configuration, or authoritative catalogs; for example, derive the source repository from a verified canonical remote without embedding credentials. Never carry example values into a real manifest. Ask for missing business facts such as cost center or criticality; keep incomplete drafts non-deployable.
3. Preserve nested namespaces and exact keys. Supply the organization namespace from trusted integration configuration, not the manifest.
4. Include source.path for multi-service/application repositories and check that condition separately from schema validation. Include business.business-unit only when the user or an authoritative catalog supplies it; never guess it.
5. Validate before delivery. Report errors with paths; distinguish structural validation from contextual and catalog checks.

## Validate and flatten

Run from any directory, replacing SKILL_DIR with the actual directory containing this file:

```bash
python3 SKILL_DIR/scripts/omd.py validate omd.yaml
python3 SKILL_DIR/scripts/omd.py flatten omd.yaml --organization sodapopco
python3 SKILL_DIR/scripts/omd.py otel-env omd.yaml --organization sodapopco --environment dev
```

The helper requires Python 3, PyYAML, and jsonschema. If unavailable, use an available Draft 2020-12 validator with the bundled schema or report the missing dependencies. Never claim validation was executed when it was not. The flatten command validates first and emits a JSON map; it does not deploy or modify resources.

## Integrate

Identify the framework that owns the change and **read its reference before editing or reviewing**. For mixed workloads, read each applicable guide. Edit the owning source, not generated artifacts. If no guide applies, report the coverage gap rather than guessing.

- [Terraform / OpenTofu](references/terraform.md)
- [AWS CDK](references/cdk.md)
- [AWS CloudFormation](references/cloudformation.md)
- [Pulumi](references/pulumi.md)
- [Serverless Framework](references/serverless-framework.md)
- [Kubernetes / EKS](references/kubernetes.md)
- [OpenTelemetry](references/opentelemetry.md)

For FinOps queries, distinguish activated billing tags, direct allocation, and shared allocation based on measured usage. Verify the billing export schema before writing executable queries.

## Refine and test

Treat v1.0 as ratified. Identify inconsistencies between the specification, schema, and platform behavior explicitly. Propose changes with rationale, examples, compatibility impact, and positive/negative tests. Do not silently modify the ratified schema or approve unknown fields. Use a new major version for breaking changes and a minor version for compatible additions.

For reviews, return structural validation status, contextual/catalog status, concrete gaps, and a corrected draft if requested. For tests, include passing and failing cases and state the verification method.
The `otel-env` command validates the manifest and independently supplied deployment target. On success, pass its single output line as the worker's `OTEL_RESOURCE_ATTRIBUTES`; on failure, do not start the worker. Runtime events and measurements belong to the application.
