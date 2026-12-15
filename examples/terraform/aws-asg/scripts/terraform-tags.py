"""Expose the framework OMD validator and flattener to Terraform."""
import json
from pathlib import Path
import subprocess
import sys

query = json.load(sys.stdin)
framework_root = Path(__file__).resolve().parents[4]
helper = framework_root / "skills" / "omd-v1" / "scripts" / "omd.py"
result = subprocess.run(
    [sys.executable, str(helper), "flatten", query["manifest"],
     "--organization", query["organization"],
     "--schema-root", str(framework_root / "schema")],
    capture_output=True,
    text=True,
)
if result.returncode:
    sys.exit(result.stderr.strip())

tags = json.loads(result.stdout)
environment_key = f"{query['organization']}:deployment:environment"
if tags[environment_key] != query["environment"]:
    sys.exit("OMD manifest environment does not match the configured target.")
print(json.dumps({"tags": json.dumps(tags)}))
