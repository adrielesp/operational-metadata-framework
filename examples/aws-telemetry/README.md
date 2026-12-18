# One manifest, two consumers

A validated OMD manifest supplies both AWS tags and stable OpenTelemetry resource identity. The example reuses the existing Terraform identity module. The Lambda handler adds operation-specific fields to a span event, not to resource tags. The console exporter is local: no collector, AWS account or backend is needed. Do not apply this example. The launch template, artifact bucket and role are placeholders.

From the repository root (Terraform 1.6+, Python virtual environment):

```sh
python -m pip install 'opentelemetry-sdk>=1.24,<2' PyYAML jsonschema
check-jsonschema --schemafile schema/v2/omd.schema.json tests/fixtures/v2/valid/complete.yaml
cd examples/aws-telemetry
terraform init -backend=false
terraform plan -refresh=false -input=false -var='organization=sodapopco' -var='environment=prod' -var='manifest_path=../../../tests/fixtures/v2/valid/complete.yaml' -out=demo.tfplan
terraform show -json demo.tfplan | python verify.py
```

Expect eleven OMD tags for the complete 2.0 fixture, including source path. Repeat with the validated minimal fixture and `manifest_path=../../minimal/omd.yaml` for ten. Paths are relative to the identity module, not this directory. An independently supplied environment that disagrees with the manifest must fail planning. Use a fresh directory/state and keep plan files out of source control.

The verifier compares Lambda's planned resource attributes with the framework helper's output for the same plan inputs. It also checks the effective bucket and Lambda tags, ASG tag propagation, and the locally exported resource and event. This demonstrates planned configuration, not live propagation. A real Lambda deployment must package the SDK and configure its exporter.

Only service, application namespace, environment, owner and cost center are exposed to telemetry. The OMD identifier syntax excludes commas and equals signs in these values. Review escaping before extending the mapping. Do not use request IDs or caller identity as metric labels. Use workload identity to join metered CPU/memory or other usage to billing periods and cost pools; a span's elapsed time is not CPU usage or a bill.

For custom tags, validate `examples/custom-tags/omd.yaml` with `schema/v2/omd.schema.json` from the repository root. Repeat the prod plan with `manifest_path=../../custom-tags/omd.yaml`. Expect two extra custom tags and no additional OMD telemetry attributes.
