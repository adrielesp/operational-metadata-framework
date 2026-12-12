# Development roadmap

Last reviewed: 2026-12-10

## Completed

- [x] Define intent-to-tag mapping, namespace structure, controlled values, and tag semantics.
- [x] Ratify OMD v1.0 (2026-11-04).
- [x] Amend the pre-release ownership field to `workload:owner` (2026-12-10); migrate examples and validators.
- [x] Create normative specification, tag reference, JSON Schema and minimal valid example.
- [x] Verify Draft 2020-12 schema and basic positive/negative validation cases.
- [x] Create and install the reusable OMD v1 skill, including a validator and deterministic flattening utility; test missing/unknown fields, duplicate keys, invalid enums and valid tag output.
- [x] Establish portable agent instructions and project context.
- [x] Add automatic IaC workflow guidance and seven linked platform reference guides; validate skill structure and links and exercise CDK guide routing with a read-only scenario.

The installed skill's utility is not evidence that an equivalent utility or CI integration exists in the project repository.

## Next: test and refine v1

- [x] Add initial automated structural regression tests, including negative fixtures checked against the expected field and schema rule.

- [ ] Add committed positive and negative manifest fixtures covering all seven namespaces, controlled values, both conditional fields, malformed YAML, duplicates, unsupported versions and identifier/path boundaries.
- [ ] Add reproducible validation commands and check-jsonschema integration.
- [ ] Review contextual/catalog checks and any schema/contract mismatches (e.g., relative path traversal and source paths). Propose corrections explicitly; do not silently revise ratified behavior.
- [ ] Exercise the skill independently on representative workload repositories and review misleading or incomplete outputs.

Acceptance: deterministic validation results, explicit contextual checks, useful error messages, and the contract, schema and examples aligned.

## Then: infrastructure and telemetry

- [x] Document multi-environment selection and add plan-only example checks.
- [ ] Verify Terraform environment-selection tests locally (CLI unavailable here).
- [ ] Build Terraform/OpenTofu reference integration for dynamic flattening, AWS provider default tags and explicit resource exceptions.
- [ ] After initial schema and Terraform/OpenTofu tests pass, evaluate Jev for advisory semantic validation, discovery and remediation recommendations; retain deterministic validation and human approval of authoritative facts.
- [ ] Test executable AWS CDK and other IaC integration examples; the skill's written reference guides are not verified deployment implementations.
- [ ] Pilot centrally versioned skill distribution and required CI checks that cannot be bypassed by deleting or modifying a local skill.
- [ ] Add pipeline validation, then EKS workload metadata mapping (including Kubernetes label and annotation constraints).
- [ ] Add OpenTelemetry attribute mapping and a sample operational query.
- [ ] Demonstrate FinOps rollups with activated CUR tags and separately investigate usage-based shared-service attribution.

Acceptance: a single validated manifest produces consistent metadata across supported targets, with coverage limitations documented and tested.

## Later

- [ ] Introduce Checkov/ASH and evaluate the AWS Labs DevSecOps pipeline template.
- [ ] Evaluate AWS Organizations tag policies, scoped SCPs, reporting-first rollout and drift remediation; document resource/API coverage gaps and exceptions.
- [ ] Expand to ECS/EC2 and additional deployment mechanisms as demand warrants.
- [ ] Coordinate future security metadata with its governing owner.
- [ ] Prepare public release: license, contribution guidance, attribution/NOTICE as needed, reproducible examples, and documentation.

## Maintenance

The Python reference workload now consumes the validated `otel-env` projection. Its local span test covers identity and activity; measuring shared compute usage remains separate.

Update this file when milestone status changes. Record evidence and remaining limitations. Keep priorities flexible; no dates or release promises are implied by this sequence.

## v1.1.0 — Custom tags

- [x] Add version-aware validation, self-service tags and Terraform mapping.
- [ ] Verify Terraform plans and target-specific tag budgets before rollout. ABAC examples are separate.
