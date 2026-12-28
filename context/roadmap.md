# Development roadmap

Last reviewed: 2026-12-16

## Completed

- [x] Define intent-to-tag mapping, namespace structure, controlled values, and tag semantics.
- [x] Ratify OMD v1.0 (2026-11-04).
- [x] Amend the pre-release ownership field to `workload:owner` (2026-12-10); migrate examples and validators.
- [x] Create normative specification, tag reference, JSON Schema and minimal valid example.
- [x] Verify Draft 2020-12 schema and basic positive/negative validation cases.
- [x] Create and install the reusable OMD skill (originally `omd-v1`, renamed `omd` in 2.0), including a validator and deterministic flattening utility; test missing/unknown fields, duplicate keys, invalid enums and valid tag output.
- [x] Establish portable agent instructions and project context.
- [x] Add automatic IaC workflow guidance and seven linked platform reference guides; validate skill structure and links and exercise CDK guide routing with a read-only scenario.

The installed skill's utility is not evidence that an equivalent utility or CI integration exists in the project repository.

## Next: test and refine v1

- [x] Add initial automated structural regression tests, including negative fixtures checked against the expected field and schema rule.

- [x] Add committed positive and negative manifest fixtures covering all seven namespaces, controlled values, both conditional fields, malformed YAML, duplicates, unsupported versions and identifier/path boundaries. Fixtures cover what the current schema enforces; cases the schema wrongly accepts are listed as mismatches below.
- [x] Add reproducible validation commands and check-jsonschema integration. `pytest` runs check-jsonschema against every fixture, and the OMD tests workflow runs it on pull requests and pushes to main.
- [ ] Review contextual/catalog checks and any schema/contract mismatches (e.g., relative path traversal and source paths). Propose corrections explicitly; do not silently revise ratified behavior. Mismatches found 2026-12-16 await a maintainer decision: `source.path` and `source.repository` accept `.` and `..` segments, and Python `jsonschema` accepts a trailing newline that check-jsonschema rejects.
- [ ] Exercise the skill independently on representative workload repositories and review misleading or incomplete outputs.

Acceptance: deterministic validation results, explicit contextual checks, useful error messages, and the contract, schema and examples aligned.

## Then: infrastructure and telemetry

- [x] Document multi-environment selection and add plan-only example checks.
- [x] Verify Terraform environment-selection tests locally (Terraform 1.9.8, 8 plan-only runs pass, 2026-12-18).
- [ ] Build Terraform/OpenTofu reference integration for dynamic flattening, AWS provider default tags and explicit resource exceptions.
- [ ] After initial schema and Terraform/OpenTofu tests pass, evaluate Jev for advisory semantic validation, discovery and remediation recommendations; retain deterministic validation and human approval of authoritative facts.
- [ ] Test executable AWS CDK and other IaC integration examples; the skill's written reference guides are not verified deployment implementations.
- [ ] Pilot centrally versioned skill distribution and required CI checks that cannot be bypassed by deleting or modifying a local skill.
- [ ] Add pipeline validation, then EKS workload metadata mapping (including Kubernetes label and annotation constraints).
- [ ] Add OpenTelemetry attribute mapping and a sample operational query.
- [ ] Demonstrate FinOps rollups with activated CUR tags and separately investigate usage-based shared-service attribution.

Acceptance: a single validated manifest produces consistent metadata across supported targets, with coverage limitations documented and tested.

## Cloud rendering and enforcement

- [x] Add explicit AWS rendering for OMD 1.0, 1.1 and 2.0 to the shared helper. Test the ASG adapter locally against the canonical schemas.
- [ ] Run the same renderer in shared CI before planning. Verify effective per-resource tags after merging team defaults, resource tags and OMD. Check collisions, service limits, ASG propagation and EBS volume tags.
- [ ] **GCP labels** — join organization, namespace and attribute with hyphens. Check the rendered key and value against label syntax and the 63-character limits. Reject collisions and exercise an actual workload in a sandbox.
- [ ] **GCP Resource Manager tags** — model key and value definitions, binding permissions and inheritance separately. Verify provider restrictions and effective bindings.
- [ ] **Azure Resource Manager** — validate key and value lengths by resource type, including storage accounts. Test case-insensitive key collisions with existing team tags and verify deployed tags.

For each target, require local and CI parity, boundary tests, actionable errors and a sandbox readback before rollout. Reject invalid output without truncating values or dropping tags.

## Later

- [ ] Introduce Checkov/ASH and evaluate the AWS Labs DevSecOps pipeline template.
- [ ] Evaluate AWS Organizations tag policies, scoped SCPs, reporting-first rollout and drift remediation; document resource/API coverage gaps and exceptions.
- [ ] Expand to ECS/EC2 and additional deployment mechanisms as demand warrants.
- [ ] Coordinate future security metadata with its governing owner.
- [ ] Consider reintroducing `market` as a governed optional field in a later 2.x minor version if a clear owner and consumer emerge (FinOps practice uses it). Until then, teams can use a `market` custom tag.
- [ ] Prepare public release: license, contribution guidance, attribution/NOTICE as needed, reproducible examples, and documentation.

## Maintenance

The Python reference workload now consumes the validated `otel-env` projection. Its local span test covers identity and activity; measuring shared compute usage remains separate.

Update this file when milestone status changes. Record evidence and remaining limitations. Keep priorities flexible; no dates or release promises are implied by this sequence.

## v1.1.0 — Custom tags

- [x] Add version-aware validation, self-service tags and Terraform mapping.
- [ ] Verify Terraform plans and target-specific tag budgets before rollout. ABAC examples are separate.

## v2.0.0 — OMD 2.0

- [x] Add the standalone OMD 2.0 specification, tag reference and `schema/v2`: business unit optional, market removed, custom tags carried over from 1.1 (ADR-025).
- [x] Record the versioning rule: contract major equals release major; published contracts never change (ADR-026).
- [x] Rename the skill to `omd`, support 2.0 in the helper and Terraform example, and move examples to 2.0. Keep 1.0 and 1.1 files unchanged.
- [x] Check every 1.0 fixture against 2.0 and add 2.0-specific fixtures.
- [x] Verify the Terraform plan tests with the Terraform CLI after correcting their manifest paths (2026-12-18).
