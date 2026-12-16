"""Structural contract tests; catalog and workload facts are outside their scope."""
import json
import unittest
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures"
SCHEMA = json.loads((ROOT / "schema/v1/omd.schema.json").read_text())
Draft202012Validator.check_schema(SCHEMA)
VALIDATOR = Draft202012Validator(SCHEMA)


def errors(path):
    return list(VALIDATOR.iter_errors(yaml.safe_load(path.read_text())))


class TestManifest(unittest.TestCase):
    def test_minimal(self):
        self.assertEqual(errors(ROOT / "examples/minimal/omd.yaml"), [])

    def test_complete(self):
        self.assertEqual(errors(FIXTURES / "valid/complete.yaml"), [])

    def test_environment_examples(self):
        for environment in ("dev", "stage", "prod"):
            with self.subTest(environment=environment):
                path = ROOT / "examples/terraform/multi-environment/environments" / environment / "omd.yaml"
                self.assertEqual(errors(path), [])
                manifest = yaml.safe_load(path.read_text())
                self.assertEqual(manifest["metadata"]["deployment"]["environment"], environment)


def negative_case(name, path, rule):
    def test(self):
        actual = errors(FIXTURES / "invalid" / (name + ".yaml"))
        self.assertEqual([(list(e.path), e.validator) for e in actual], [(path, rule)])
    return test


for name, path, rule in [
    ("missing-owner", ["metadata", "workload"], "required"),
    ("invalid-environment", ["metadata", "deployment", "environment"], "enum"),
    ("invalid-criticality", ["metadata", "operations", "criticality"], "enum"),
    ("invalid-manager", ["metadata", "provisioning", "managed-by"], "enum"),
    ("unknown-namespace", ["metadata"], "additionalProperties"),
    ("unknown-attribute", ["metadata", "workload"], "additionalProperties"),
    ("unsupported-version", ["schema-version"], "const"),
    ("invalid-identifier", ["metadata", "business", "product"], "pattern"),
    ("numeric-cost-center", ["metadata", "cost", "cost-center"], "type"),
]:
    setattr(TestManifest, "test_" + name.replace("-", "_"), negative_case(name, path, rule))
