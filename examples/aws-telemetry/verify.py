"""Check a saved plan, then run the handler with its exact planned environment."""
import json
import os
from pathlib import Path
import subprocess
import sys
from urllib.parse import unquote

document = json.load(sys.stdin)
plan = document["planned_values"]
tags = plan["outputs"]["expected_tags"]["value"]
resources = {r["address"]: r["values"] for r in plan["root_module"]["resources"]}
for addr, purpose in [("aws_s3_bucket.records", "records"), ("aws_lambda_function.worker", "worker")]:
    assert resources[addr]["tags_all"] == {**tags, "Purpose": purpose}, addr
blocks = resources["aws_autoscaling_group.workers"]["tag"]
assert {b["key"]: b["value"] for b in blocks if b["propagate_at_launch"]} == {**tags, "Purpose": "workers"}
attrs = resources["aws_lambda_function.worker"]["environment"][0]["variables"]["OTEL_RESOURCE_ATTRIBUTES"]
env = {**os.environ, "OTEL_RESOURCE_ATTRIBUTES": attrs}
variables = document["variables"]
root = Path(__file__).resolve().parents[2]
helper = root / "skills/omd/scripts/omd.py"
manifest = root / "examples/terraform/multi-environment" / variables["manifest_path"]["value"]
projection = subprocess.check_output([sys.executable, str(helper), "otel-env", str(manifest),
    "--organization", variables["organization"]["value"],
    "--environment", variables["environment"]["value"]], text=True).strip()
assert projection == attrs, "Planned Terraform resource attributes differ from helper output"
env.pop("OTEL_SERVICE_NAME", None)
env["OTEL_TRACES_SAMPLER"] = "always_on"
result = subprocess.check_output([sys.executable, str(Path(__file__).with_name("handler.py"))], env=env, text=True)
span = json.loads(result)
expected = dict(pair.split("=", 1) for pair in attrs.split(","))
for key, value in expected.items():
    assert span["resource"]["attributes"][key] == unquote(value), key
assert span["events"][0]["attributes"]["items.checked"] == 1
print(result)
