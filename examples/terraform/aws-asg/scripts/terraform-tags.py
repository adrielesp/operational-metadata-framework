"""Expose the framework OMD AWS renderer to Terraform."""
import json
from pathlib import Path
import subprocess
import sys

query = json.load(sys.stdin)
framework_root = Path(__file__).resolve().parents[4]
helper = framework_root / "skills" / "omd-v1" / "scripts" / "omd.py"
result = subprocess.run(
    [sys.executable, str(helper), "render", query["manifest"],
     "--target", "aws", "--environment", query["environment"],
     "--organization", query["organization"],
     "--schema-root", str(framework_root / "schema")],
    capture_output=True,
    text=True,
)
if result.returncode:
    sys.exit(result.stderr.strip())

print(json.dumps({"tags": result.stdout.strip()}))
