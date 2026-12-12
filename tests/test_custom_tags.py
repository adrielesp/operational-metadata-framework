import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/omd-v1"
SAMPLE = ROOT / "examples/custom-tags/omd.yaml"
BASE = ROOT / "examples/minimal/omd.yaml"
SCHEMA = ROOT / "schema/v1.1/omd.schema.json"


def invoke(path, command="flatten"):
    return subprocess.run([sys.executable, str(SKILL / "scripts/omd.py"), command,
                           str(path), "--organization", "demo", "--environment", "prod"],
                          capture_output=True, text=True)


class CustomTags(unittest.TestCase):
    def test_bundled_schema(self):
        self.assertEqual(SCHEMA.read_bytes(), (SKILL / "references/omd-1.1.schema.json").read_bytes())

    def test_projection(self):
        baseline = json.loads(invoke(BASE).stdout)
        self.assertEqual(json.loads(invoke(SAMPLE).stdout), {
            **baseline, "demo:custom:feature": "stock-alerts", "demo:custom:release-track": "canary"})
        actual = invoke(SAMPLE, "otel-env")
        self.assertEqual(actual.returncode, 0, actual.stderr)
        self.assertEqual(actual.stdout, invoke(BASE, "otel-env").stdout)

    def test_extension_rules(self):
        validator = Draft202012Validator(json.loads(SCHEMA.read_text()))
        doc = yaml.safe_load(SAMPLE.read_text())
        del doc["custom-tags"]
        validator.validate(doc)
        for tags in [{}, {"my-new-key": "007"}]:
            validator.validate({**doc, "custom-tags": tags})
        for tags in [None, [], {"a": 1}, {"a": {}}, {"a": " "}, {"aws:key": "x"},
                     {"demo:workload:owner": "x"}, {"Bad": "x"}, {"a": "x\ny"}]:
            with self.subTest(tags=tags):
                self.assertFalse(validator.is_valid({**doc, "custom-tags": tags}))
        doc["metadata"]["workload"]["owenr"] = "oops"
        self.assertFalse(validator.is_valid(doc))

    def test_reject_invalid_inputs_without_output(self):
        source = SAMPLE.read_text()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "omd.yaml"
            for invalid in [source.replace("1.1", "1.0"), source.replace("1.1", "1.2"),
                            source + "\n  feature: duplicate\n"]:
                path.write_text(invalid)
                result = invoke(path)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertTrue(result.stderr)
