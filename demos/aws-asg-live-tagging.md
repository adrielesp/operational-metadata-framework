# Live AWS demo: OMD tags on EC2 Auto Scaling

Use this walkthrough to show OMD v1.1 validation and tag propagation in an AWS
sandbox. The demo deploys one disposable EC2 instance and incurs AWS charges
while resources run.

## Set up the example

Open the [AWS Auto Scaling Terraform example](../examples/terraform/aws-asg/README.md)
and follow its setup instructions for Python dependencies, sandbox credentials,
and `terraform.tfvars`. Run the commands below from the example directory with
the Python virtual environment active. Keep the sample manifest's
`release-track: canary` for the first deployment.

```sh
aws sts get-caller-identity
terraform init
terraform validate
```

Confirm the AWS account matches the sandbox account configured in Terraform.

## 1. Show a manifest error

Temporarily add `release-track: canary` under `metadata.workload` in
`omd.yaml`. Leave the existing root-level `custom-tags` entry in place.

```sh
terraform plan
```

The plan should fail with a schema error for the unexpected key under
`metadata.workload`. Remove that extra line before continuing.

## 2. Deploy and verify tags

```sh
terraform plan -out=pilot.tfplan
terraform show pilot.tfplan
```

Point out the Auto Scaling group tag blocks with propagation enabled and the
launch template's `volume` tag specification. Confirm the plan uses the
expected OMD prefix and includes the custom `release-track` tag.

```sh
terraform apply pilot.tfplan
python3 scripts/verify-tags.py
```

The script compares the expected tags with AWS responses for the group,
launch template, instance, and attached EBS volumes. If the instance is
still launching, rerun the script once it is `InService`. Record the instance
ID it prints.

## 3. Change a custom tag and verify a new launch

Change `custom-tags.release-track` from `canary` to `stable` in `omd.yaml`.
Scale the group down and wait for the old instance to terminate.

```sh
terraform apply -var=instance_count=0
```

Restore the example's default count of one, then verify the tags again.

```sh
terraform apply
terraform output -json expected_tags
python3 scripts/verify-tags.py
```

Confirm the expected tag map has `release-track=stable` under your
organization's custom namespace. The verification script should pass for
the new instance ID and its volume. This demonstrates that the new value
reaches resources created at launch.

## 4. Clean up

```sh
terraform destroy
```

Review the destroy plan before confirming. Keep the Terraform state until
cleanup completes.
