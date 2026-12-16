"""Structural contract tests; catalog and workload facts are outside their scope."""
import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures"
SCHEMAS = {"1.0": ROOT / "schema/v1/omd.schema.json", "1.1": ROOT / "schema/v1.1/omd.schema.json"}
VALIDATORS = {}
for _version, _path in SCHEMAS.items():
    _schema = json.loads(_path.read_text())
    Draft202012Validator.check_schema(_schema)
    VALIDATORS[_version] = Draft202012Validator(_schema)
VALIDATOR = VALIDATORS["1.0"]
NAMESPACES = set(json.loads(SCHEMAS["1.0"].read_text())["$defs"]["metadata"]["required"])

# The skill's loader is the project's reference for rejecting duplicate YAML keys.
_spec = importlib.util.spec_from_file_location("omd", ROOT / "skills/omd-v1/scripts/omd.py")
omd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(omd)


def load(path):
    return yaml.load(path.read_text(), Loader=omd.UniqueLoader)


def errors(path, version="1.0"):
    manifest = load(path)
    if version != "1.0":
        manifest["schema-version"] = version
    return list(VALIDATORS[version].iter_errors(manifest))


def check_jsonschema(schema, paths):
    return subprocess.run([sys.executable, "-m", "check_jsonschema", "--schemafile", str(schema),
                           *map(str, paths)], capture_output=True, text=True)


VALID = sorted((FIXTURES / "valid").glob("*.yaml"))
EXAMPLES = [ROOT / "examples/minimal/omd.yaml"] + [
    ROOT / "examples/terraform/multi-environment/environments" / environment / "omd.yaml"
    for environment in ("dev", "stage", "prod")]
MALFORMED = sorted((FIXTURES / "malformed").glob("*.yaml"))

# Each negative fixture differs from the minimal example by one fault: (instance path, schema rule).
# A fault that breaks more than one rule lists every rule it breaks.
INVALID = {
    "missing-product": (["metadata", "business"], "required"),
    "missing-owner": (["metadata", "workload"], "required"),
    "missing-environment": (["metadata", "deployment"], "required"),
    "missing-criticality": (["metadata", "operations"], "required"),
    "missing-cost-center": (["metadata", "cost"], "required"),
    "missing-managed-by": (["metadata", "provisioning"], "required"),
    "missing-repository": (["metadata", "source"], "required"),
    "missing-namespace": (["metadata"], "required"),
    "unknown-namespace": (["metadata"], "additionalProperties"),
    "unknown-attribute": (["metadata", "workload"], "additionalProperties"),
    "unknown-root-property": ([], "additionalProperties"),
    "unsupported-version": (["schema-version"], "const"),
    "unquoted-version": (["schema-version"], ["type", "const"]),
    "null-value": (["metadata", "workload", "service"], "type"),
    "invalid-environment": (["metadata", "deployment", "environment"], "enum"),
    "invalid-criticality": (["metadata", "operations", "criticality"], "enum"),
    "invalid-manager": (["metadata", "provisioning", "managed-by"], "enum"),
    "invalid-identifier": (["metadata", "business", "product"], "pattern"),
    "market-removed": (["metadata", "business"], "additionalProperties"),
    "numeric-cost-center": (["metadata", "cost", "cost-center"], "type"),
    "identifier-too-long": (["metadata", "workload", "owner"], "maxLength"),
    "identifier-empty": (["metadata", "workload", "owner"], ["minLength", "pattern"]),
    "identifier-leading-hyphen": (["metadata", "workload", "owner"], "pattern"),
    "identifier-trailing-hyphen": (["metadata", "workload", "owner"], "pattern"),
    "identifier-double-hyphen": (["metadata", "workload", "owner"], "pattern"),
    "identifier-underscore": (["metadata", "workload", "owner"], "pattern"),
    "identifier-list": (["metadata", "workload", "owner"], "pattern"),
    "repository-url": (["metadata", "source", "repository"], "pattern"),
    "repository-missing-organization": (["metadata", "source", "repository"], "pattern"),
    "repository-uppercase": (["metadata", "source", "repository"], "pattern"),
    "path-absolute": (["metadata", "source", "path"], "pattern"),
    "path-trailing-slash": (["metadata", "source", "path"], "pattern"),
    "path-empty-segment": (["metadata", "source", "path"], "pattern"),
    "path-url": (["metadata", "source", "path"], "pattern"),
    "path-uppercase": (["metadata", "source", "path"], "pattern"),
    "path-empty": (["metadata", "source", "path"], ["minLength", "pattern"]),
}
VERSION_CASES = {"unsupported-version", "unquoted-version"}


def faults(path, version="1.0"):
    return sorted((list(e.path), e.validator) for e in errors(path, version))


def expected_faults(path, rules):
    return sorted((path, rule) for rule in ([rules] if isinstance(rules, str) else rules))


class TestManifest(unittest.TestCase):
    def test_valid_fixtures_and_examples(self):
        for path in VALID + EXAMPLES:
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertEqual(errors(path), [])

    def test_environment_examples(self):
        for path in EXAMPLES[1:]:
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertEqual(load(path)["metadata"]["deployment"]["environment"], path.parent.name)

    def test_optional_and_conditional_fields_are_independent(self):
        cases = {"minimal": EXAMPLES[0], "complete": FIXTURES / "valid/complete.yaml",
                 "business-unit-omitted": FIXTURES / "valid/business-unit-omitted.yaml",
                 "path-only": FIXTURES / "valid/path-only.yaml"}
        expected = {"minimal": (True, False), "complete": (True, True),
                    "business-unit-omitted": (False, False), "path-only": (True, True)}
        for name, path in cases.items():
            with self.subTest(case=name):
                metadata = load(path)["metadata"]
                present = ("business-unit" in metadata["business"], "path" in metadata["source"])
                self.assertEqual(present, expected[name])
                self.assertEqual(errors(path), [])

    def test_every_invalid_fixture_is_listed(self):
        self.assertEqual({p.stem for p in (FIXTURES / "invalid").glob("*.yaml")}, set(INVALID))

    def test_missing_attribute_covers_every_namespace(self):
        covered = {path[1] for name, (path, rule) in INVALID.items()
                   if name.startswith("missing-") and len(path) == 2}
        self.assertEqual(covered, NAMESPACES)
        self.assertEqual(len(NAMESPACES), 7)

    def test_v1_1_keeps_strict_metadata(self):
        for path in VALID + EXAMPLES:
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertEqual(errors(path, "1.1"), [])
        for name, (path, rules) in INVALID.items():
            if name in VERSION_CASES:
                continue
            with self.subTest(name=name):
                self.assertEqual(faults(FIXTURES / "invalid" / (name + ".yaml"), "1.1"),
                                 expected_faults(path, rules))

    def test_malformed_yaml_is_rejected_before_validation(self):
        for path in MALFORMED:
            with self.subTest(path=path.name):
                with self.assertRaises((yaml.YAMLError, ValueError)):
                    load(path)
                result = subprocess.run([sys.executable, str(ROOT / "skills/omd-v1/scripts/omd.py"),
                                         "validate", str(path)], capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertTrue(result.stderr)


class TestCheckJsonschema(unittest.TestCase):
    """check-jsonschema must agree with the Python validator on every fixture."""

    def test_schemas_pass_metaschema(self):
        result = subprocess.run([sys.executable, "-m", "check_jsonschema", "--check-metaschema",
                                 *map(str, SCHEMAS.values())], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_valid_manifests_pass(self):
        result = check_jsonschema(SCHEMAS["1.0"], VALID + EXAMPLES)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        result = check_jsonschema(SCHEMAS["1.1"], [ROOT / "examples/custom-tags/omd.yaml"])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_invalid_manifests_fail(self):
        paths = [FIXTURES / "invalid" / (name + ".yaml") for name in INVALID]
        result = check_jsonschema(SCHEMAS["1.0"], paths)
        self.assertNotEqual(result.returncode, 0)
        reported = {line.split("::", 1)[0].strip() for line in result.stdout.splitlines() if "::" in line}
        self.assertEqual(reported, {str(path) for path in paths})

    def test_malformed_manifests_fail(self):
        for path in MALFORMED:
            with self.subTest(path=path.name):
                result = check_jsonschema(SCHEMAS["1.0"], [path])
                self.assertNotEqual(result.returncode, 0, result.stdout)


def negative_case(name, path, rules):
    def test(self):
        self.assertEqual(faults(FIXTURES / "invalid" / (name + ".yaml")), expected_faults(path, rules))
    return test


for _name, (_path, _rules) in INVALID.items():
    setattr(TestManifest, "test_" + _name.replace("-", "_"), negative_case(_name, _path, _rules))
