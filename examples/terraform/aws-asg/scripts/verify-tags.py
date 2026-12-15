"""Compare Terraform's expected OMD tags with a running pilot stack."""
import json
import subprocess
import sys


def read_json(*command):
    return json.loads(subprocess.check_output(command, text=True))


def check_tags(label, items, expected):
    actual = {item["Key"]: item["Value"] for item in items}
    mismatches = {
        key: {"expected": value, "actual": actual.get(key)}
        for key, value in expected.items()
        if actual.get(key) != value
    }
    if mismatches:
        sys.exit(f"{label}: {json.dumps(mismatches, indent=2)}")
    print(f"PASS {label}: {len(expected)} expected OMD tags")


outputs = read_json("terraform", "output", "-json")
expected = outputs["expected_tags"]["value"]
region = outputs["region"]["value"]
asg_name = outputs["asg_name"]["value"]
template_id = outputs["launch_template_id"]["value"]


def aws(service, operation, *args):
    return read_json("aws", service, operation, *args,
                     "--region", region, "--output", "json", "--no-cli-pager")


identity = aws("sts", "get-caller-identity")
if identity["Account"] != outputs["account_id"]["value"]:
    sys.exit("AWS CLI is authenticated to a different account from the pilot.")

group, = aws("autoscaling", "describe-auto-scaling-groups",
             "--auto-scaling-group-names", asg_name)["AutoScalingGroups"]
check_tags("Auto Scaling group with propagation enabled",
           [tag for tag in group["Tags"] if tag["PropagateAtLaunch"]], expected)
template, = aws("ec2", "describe-launch-templates",
                "--launch-template-ids", template_id)["LaunchTemplates"]
check_tags(template_id, template.get("Tags", []), expected)

members = group.get("Instances", [])
if len(members) != 1 or members[0]["LifecycleState"] != "InService":
    sys.exit("Expected one InService instance. Retry after Auto Scaling stabilizes.")

instance_id = members[0]["InstanceId"]
reservation, = aws("ec2", "describe-instances", "--instance-ids",
                   instance_id)["Reservations"]
instance, = reservation["Instances"]
check_tags(instance_id, instance.get("Tags", []), expected)

volume_ids = [
    mapping["Ebs"]["VolumeId"] for mapping in instance["BlockDeviceMappings"]
    if "Ebs" in mapping
]
if not volume_ids:
    sys.exit("No attached EBS volumes found.")
volumes = aws("ec2", "describe-volumes", "--volume-ids", *volume_ids)["Volumes"]
if {volume["VolumeId"] for volume in volumes} != set(volume_ids):
    sys.exit("Could not inspect every attached EBS volume.")
for volume in volumes:
    check_tags(volume["VolumeId"], volume.get("Tags", []), expected)
