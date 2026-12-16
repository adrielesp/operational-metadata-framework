import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/omd"
SAMPLE = ROOT / "examples/custom-tags/omd.yaml"
BASE = ROOT / "examples/minimal/omd.yaml"
SCHEMAS = {"1.1": ROOT / "schema/v1.1/omd.schema.json", "2.0": ROOT / "schema/v2/omd.schema.json"}
BUNDLED = {"1.0": "omd.schema.json", "1.1": "omd-1.1.schema.json", "2.0": "omd-2.0.schema.json"}


def invoke(path, command="flatten"):
    return subprocess.run([sys.executable, str(SKILL / "scripts/omd.py"), command,
                           str(path), "--organization", "demo", "--environment", "prod"],
                          capture_output=True, text=True)


class CustomTags(unittest.TestCase):
    def test_bundled_schemas(self):
        canonical = {"1.0": ROOT / "schema/v1/omd.schema.json", **SCHEMAS}
        for version, name in BUNDLED.items():
            with self.subTest(version=version):
                self.assertEqual(canonical[version].read_bytes(), (SKILL / "references" / name).read_bytes())

    def test_v1_1_projection(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "omd.yaml"
            path.write_text(SAMPLE.read_text().replace('"2.0"', '"1.1"', 1))
            self.assertEqual(json.loads(invoke(path).stdout), json.loads(invoke(SAMPLE).stdout))

    def test_projection(self):
        baseline = json.loads(invoke(BASE).stdout)
        self.assertEqual(json.loads(invoke(SAMPLE).stdout), {
            **baseline, "demo:custom:feature": "stock-alerts", "demo:custom:release-track": "canary"})
        actual = invoke(SAMPLE, "otel-env")
        self.assertEqual(actual.returncode, 0, actual.stderr)
        self.assertEqual(actual.stdout, invoke(BASE, "otel-env").stdout)

    def test_extension_rules(self):
        for version, schema in SCHEMAS.items():
            with self.subTest(version=version):
                self.check_extension_rules(version, Draft202012Validator(json.loads(schema.read_text())))

    def check_extension_rules(self, version, validator):
        doc = yaml.safe_load(SAMPLE.read_text())
        doc["schema-version"] = version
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
            for invalid in [source.replace('"2.0"', '"1.0"', 1), source.replace('"2.0"', '"2.1"', 1),
                            source + "\n  feature: duplicate\n"]:
                path.write_text(invalid)
                result = invoke(path)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertTrue(result.stderr)
