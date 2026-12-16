# Derive Terraform tags from OMD

This local example turns each metadata leaf into one organization:namespace:attribute tag. The organization comes from trusted configuration, not the manifest. There are no providers, resources, or credentials.

Run the commands in this README from the framework repository root. Validate the inputs first. Terraform decodes YAML; it does not enforce the OMD schema or verify catalog membership.

```sh
check-jsonschema --schemafile schema/v2/omd.schema.json examples/minimal/omd.yaml tests/fixtures/v2/valid/complete.yaml
terraform -chdir=examples/terraform/multi-environment init -backend=false
terraform -chdir=examples/terraform/multi-environment test
terraform -chdir=examples/terraform/multi-environment plan -input=false -var='organization=sodapopco' -var='environment=prod' -var='manifest_path=../../minimal/omd.yaml'
```

Use Terraform 1.6 or newer in the 1.x series. All tests use plan mode and supply their own environment and manifest path; do not pass deployment variables to the test suite. The explicitly selected minimal example displays ten tags; the complete 2.0 fixture adds source:path without changing the transformation. The module also accepts 1.0 and 1.1 manifests. No apply is necessary.

## Multi-environment example

The `environments/dev/omd.yaml`, `environments/stage/omd.yaml`, and `environments/prod/omd.yaml` files are complete fictional manifests. Each deployment selects a single path relative to the module. Supply the expected environment independently from the pipeline or root configuration, not from the YAML.

```sh
check-jsonschema --schemafile schema/v2/omd.schema.json examples/terraform/multi-environment/environments/*/omd.yaml
terraform -chdir=examples/terraform/multi-environment plan -var='organization=sodapopco' -var='environment=dev' -var='manifest_path=environments/dev/omd.yaml'
```

The output precondition fails if the target environment and manifest disagree. A missing file fails during decoding. The caller must resolve exactly one path; no directory scanning, fallback, or inheritance occurs. This is a local demonstration, not a deployment enforcement gate. Full schema validation and contextual checks remain separate.

There is no default manifest path. For manual plans, supply all three variables; use `-input=false` to fail immediately if one is missing. The suite contains seven plan-only cases: minimal, complete, dev, stage, prod, an expected environment mismatch, and an empty path. To manually verify missing-file rejection, run:

```sh
terraform -chdir=examples/terraform/multi-environment plan -var='organization=sodapopco' -var='environment=dev' -var='manifest_path=environments/missing/omd.yaml'
```

Expect a nonzero exit status and a missing-file diagnostic.

For separate Terraform roots under `infrastructure/dev/`, `infrastructure/stage/`, and `infrastructure/prod/`, place each manifest alongside its root configuration and set the relative manifest path to `omd.yaml`.

## Custom tags

Validate the custom-tags manifest and plan with custom tags.

```sh
check-jsonschema --schemafile schema/v2/omd.schema.json examples/custom-tags/omd.yaml
terraform -chdir=examples/terraform/multi-environment plan -var='organization=sodapopco' -var='environment=prod' -var='manifest_path=../../custom-tags/omd.yaml'
```

Expect ten baseline tags and two custom tags, including the following.

```hcl
"sodapopco:custom:feature" = "stock-alerts"
```

When adapting this example to a workload, check the final resource tags for conflicts and service limits.