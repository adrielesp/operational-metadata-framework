# Derive Terraform tags from OMD

This local example turns each metadata leaf into one organization:namespace:attribute tag. The organization comes from trusted configuration, not the manifest. There are no providers, resources, or credentials.

From the framework repository root, validate the inputs first. Terraform decodes YAML; it does not enforce the OMD schema or verify catalog membership.

```sh
check-jsonschema --schemafile schema/v1/omd.schema.json examples/minimal/omd.yaml tests/fixtures/valid/complete.yaml
terraform -chdir=examples/terraform init -backend=false
terraform -chdir=examples/terraform test
terraform -chdir=examples/terraform plan -var='organization=sodapopco'
```

Use Terraform 1.6 or newer in the 1.x series. Both tests use plan mode. The default plan displays ten tags from the minimal example; the complete fixture adds business:market and source:path without changing the transformation. No apply is necessary.
