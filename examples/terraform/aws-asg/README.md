# OMD v1.1 EC2 Auto Scaling pilot

This example deploys one disposable EC2 instance using a reusable module in
`modules/asg`. Use an existing subnet in an AWS sandbox account. The root example
looks up the x86-64 Amazon Linux 2023 AMI from a public SSM parameter and creates a
security group with no ingress or egress rules. The instance has no public IP,
key pair, or instance profile, and requires IMDSv2. AWS charges for resources
created during the pilot.

| Resource | Tag mechanism |
| --- | --- |
| Auto Scaling group | Explicit group tags with propagation enabled |
| EC2 instance | Group tags copied at launch |
| EBS volume | Launch template volume tag specification |
| Launch template | Explicit resource tags |
| Security group | Explicit resource tags |

The root configuration validates `omd.yaml` and derives both baseline and custom
tags using the shared helper at
`skills/omd-v1/scripts/omd.py` and the framework checkout's canonical
schemas at `schema/v1/omd.schema.json` and `schema/v1.1/omd.schema.json`.
Keep this example at `examples/terraform/aws-asg/` in that checkout.
The Terraform adapter locates the framework root from its own file path and
passes the canonical schema directory to the helper. Terraform compares the manifest's
environment with the separately configured target. Use catalog-approved values
when testing with real organizational metadata. The supplied example is fictional.
The module accepts the resulting tag map and expects callers to validate the
manifest before passing the map. The example uses a provider without default tags
so the tested mechanisms are explicit.

## Run the pilot

Use Terraform 1.7 or later in the 1.x series, Python 3, AWS CLI v2, and AWS
credentials for a sandbox where you can deploy and delete the pilot resources.
Your identity needs access to read the subnet and public SSM parameter, manage
the security group, launch template and Auto Scaling group, and describe the
resulting EC2 resources. The account may need permission to create the Auto
Scaling service-linked role if it has never used Auto Scaling.

From the directory containing this README:

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 ../../../skills/omd-v1/scripts/omd.py validate omd.yaml \
  --schema-root ../../../schema
cp terraform.tfvars.example terraform.tfvars # First run only
```

The validation command reports the selected schema path and checks the sample
manifest. Run it again after changing the manifest.

Set the region, sandbox account ID, existing subnet, organization prefix and
independently configured environment in `terraform.tfvars`. Use the same
credentials for Terraform and the AWS CLI, for example by exporting
`AWS_PROFILE`. Update `omd.yaml` for your workload. For the included
`sodapopco` example, expect ten governed tags and
`sodapopco:custom:release-track=canary`.

```sh
terraform init
terraform validate
terraform plan -out=pilot.tfplan
terraform apply pilot.tfplan
python3 scripts/verify-tags.py
```

Review the saved plan before applying. The verification script reads Terraform
outputs and compares the expected key/value pairs with tags returned by AWS.
It tolerates extra tags such as AWS-managed tags. If the instance is still
launching, wait for it to reach `InService` and run the script again.

## Test a custom tag change

1. Record the instance ID printed by the verification script.
2. Change `release-track` from `canary` to `stable` in `omd.yaml`.
3. Run `terraform apply -var=instance_count=0` and review the plan before
   approving it. Wait until the old instance has terminated.
4. Run `terraform apply` with the default count of one, then run
   `python3 scripts/verify-tags.py`. Check that the instance ID is new and
   that the script passes for the group, replacement instance and its volume.

ASG propagation and the volume tag specification take effect at launch.
The intentional scale-down and relaunch show that the updated value reaches
new resources.

## Clean up

Run `terraform destroy` and review the plan before confirming. Keep local
state until cleanup completes. The existing subnet is read by a data source.
