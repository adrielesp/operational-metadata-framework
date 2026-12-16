import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / "skills/omd/scripts/omd.py"
SAMPLE = ROOT / "examples/custom-tags/omd.yaml"


def invoke(path, command="render", target="aws", environment="prod"):
    args = [sys.executable, str(HELPER), command, str(path), "--organization", "sodapopco",
            "--schema-root", str(ROOT / "schema"), "--environment", environment]
    if command == "render":
        args.extend(["--target", target])
    return subprocess.run(args, capture_output=True, text=True)


@pytest.mark.parametrize("path", [SAMPLE, ROOT / "examples/minimal/omd.yaml",
                                  ROOT / "tests/fixtures/v2/valid/business-unit-omitted.yaml"])
def test_preserves_valid_tags(path):
    result = invoke(path)
    assert result.returncode == 0, result.stderr
    assert result.stdout == invoke(path, "flatten").stdout


def test_omitted_business_unit_produces_no_tag():
    tags = json.loads(invoke(ROOT / "tests/fixtures/v2/valid/business-unit-omitted.yaml").stdout)
    assert len(tags) == 10
    assert "sodapopco:business:business-unit" not in tags
    assert not any(key.endswith(":market") for key in tags)


@pytest.mark.parametrize("key,value,count,error", [
    ("a" * 111, "x" * 256, 50, None),
    ("a" * 112, "x", 50, "129 characters"),
    ("feature", "x" * 257, 50, "257 characters"),
    ("feature", "valid", 51, "maximum 50"),
    ("feature", "bad!", 11, "invalid value character"),
    ("feature", "aws:reserved", 11, "reserved prefix"),
])
def test_boundaries(tmp_path, key, value, count, error):
    doc = yaml.safe_load(SAMPLE.read_text())
    doc["custom-tags"] = {key: value, **{f"key-{i}": "ok" for i in range(count - 11)}}
    path = tmp_path / "omd.yaml"
    path.write_text(yaml.safe_dump(doc))
    result = invoke(path)
    if error:
        assert result.returncode and error in result.stderr and not result.stdout
    else:
        assert result.returncode == 0, result.stderr
        tags = json.loads(result.stdout)
        assert len(tags) == count
        assert tags[f"sodapopco:custom:{key}"] == value


def test_rejects_wrong_target():
    for result in (invoke(SAMPLE, target="gcp"), invoke(SAMPLE, environment="dev")):
        assert result.returncode and not result.stdout


def test_asg_adapter():
    pilot = ROOT / "examples/terraform/aws-asg"
    query = dict(manifest="omd.yaml", organization="sodapopco", environment="dev")
    result = subprocess.run([sys.executable, "scripts/terraform-tags.py"], cwd=pilot,
                            input=json.dumps(query), text=True, capture_output=True)
    assert result.returncode == 0, result.stderr
    tags = json.loads(json.loads(result.stdout)["tags"])
    assert tags["sodapopco:custom:release-track"] == "canary"
