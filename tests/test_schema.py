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
SCHEMAS = {"1.0": ROOT / "schema/v1/omd.schema.json", "1.1": ROOT / "schema/v1.1/omd.schema.json",
           "2.0": ROOT / "schema/v2/omd.schema.json"}
VALIDATORS = {}
for _version, _path in SCHEMAS.items():
    _schema = json.loads(_path.read_text())
    Draft202012Validator.check_schema(_schema)
    VALIDATORS[_version] = Draft202012Validator(_schema)
VALIDATOR = VALIDATORS["1.0"]
NAMESPACES = set(json.loads(SCHEMAS["1.0"].read_text())["$defs"]["metadata"]["required"])

# The skill's loader is the project's reference for rejecting duplicate YAML keys.
_spec = importlib.util.spec_from_file_location("omd", ROOT / "skills/omd/scripts/omd.py")
omd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(omd)


def load(path):
    return yaml.load(path.read_text(), Loader=omd.UniqueLoader)


def errors(path, version="1.0", swap=True):
    """Validate against one version. With swap, a supported declared version is replaced by it,
    so the same fixture checks every version's metadata rules; version faults stay as written."""
    manifest = load(path)
    if swap and manifest.get("schema-version") in SCHEMAS:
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
# 2.0 documents that cannot be read as 1.x: custom tags, or the skill's 2.0 template.
V2_DOCUMENTS = [ROOT / "examples/custom-tags/omd.yaml", ROOT / "examples/terraform/aws-asg/omd.yaml",
                ROOT / "skills/omd/assets/omd.yaml"]
V2_VALID = sorted((FIXTURES / "v2/valid").glob("*.yaml"))
V2_INVALID = {
    "market-removed": (["metadata", "business"], "additionalProperties"),
    "missing-product": (["metadata", "business"], "required"),
    "version-1-1": (["schema-version"], "const"),
    "version-2-1": (["schema-version"], "const"),
}
# 1.0 fixtures whose result differs under 2.0; every other 1.0 fixture gives the same result.
V2_CHANGED = {
    "complete": (["metadata", "business"], "additionalProperties"),
    "market-only": (["metadata", "business"], "additionalProperties"),
    "invalid-market": (["metadata", "business"], "additionalProperties"),
    "missing-business-unit": None,
}

# Each negative fixture differs from the minimal example by one fault: (instance path, schema rule).
# A fault that breaks more than one rule lists every rule it breaks.
INVALID = {
    "missing-business-unit": (["metadata", "business"], "required"),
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
    "invalid-market": (["metadata", "business", "market"], "pattern"),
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

    def test_conditional_fields_are_optional_and_independent(self):
        cases = {"minimal": EXAMPLES[0], "complete": FIXTURES / "valid/complete.yaml",
                 "market-only": FIXTURES / "valid/market-only.yaml",
                 "path-only": FIXTURES / "valid/path-only.yaml"}
        expected = {"minimal": (False, False), "complete": (True, True),
                    "market-only": (True, False), "path-only": (False, True)}
        for name, path in cases.items():
            with self.subTest(case=name):
                metadata = load(path)["metadata"]
                present = ("market" in metadata["business"], "path" in metadata["source"])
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

    def test_v2_reuses_v1_fixtures(self):
        for path in VALID + EXAMPLES:
            with self.subTest(path=path.relative_to(ROOT)):
                changed = V2_CHANGED.get(path.stem)
                expected = expected_faults(*changed) if changed else []
                self.assertEqual(faults(path, "2.0"), expected)
        for name, (path, rules) in INVALID.items():
            if name in VERSION_CASES:
                continue
            with self.subTest(name=name):
                expected = V2_CHANGED.get(name, (path, rules))
                self.assertEqual(faults(FIXTURES / "invalid" / (name + ".yaml"), "2.0"),
                                 expected_faults(*expected) if expected else [])

    def test_v2_fixtures(self):
        self.assertEqual({p.stem for p in (FIXTURES / "v2/invalid").glob("*.yaml")}, set(V2_INVALID))
        for path in V2_VALID + V2_DOCUMENTS:
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertEqual(load(path)["schema-version"], "2.0")
                self.assertEqual(errors(path, "2.0", swap=False), [])
        for name, (path, rules) in V2_INVALID.items():
            with self.subTest(name=name):
                fixture = FIXTURES / "v2/invalid" / (name + ".yaml")
                self.assertEqual(sorted((list(e.path), e.validator) for e in errors(fixture, "2.0", swap=False)),
                                 expected_faults(path, rules))

    def test_v2_business_unit_is_optional_and_market_is_removed(self):
        business = json.loads(SCHEMAS["2.0"].read_text())["$defs"]["business"]
        self.assertEqual(business["required"], ["product"])
        self.assertEqual(set(business["properties"]), {"business-unit", "product"})

    def test_v2_missing_attribute_covers_every_namespace(self):
        covered = {path[1] for name, (path, rule) in {**INVALID, **V2_INVALID}.items()
                   if name.startswith("missing-") and len(path) == 2 and name not in V2_CHANGED}
        self.assertEqual(covered, NAMESPACES)

    def test_malformed_yaml_is_rejected_before_validation(self):
        for path in MALFORMED:
            with self.subTest(path=path.name):
                with self.assertRaises((yaml.YAMLError, ValueError)):
                    load(path)
                result = subprocess.run([sys.executable, str(ROOT / "skills/omd/scripts/omd.py"),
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
        result = check_jsonschema(SCHEMAS["1.0"], VALID)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        result = check_jsonschema(SCHEMAS["2.0"], V2_VALID + EXAMPLES + V2_DOCUMENTS)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_invalid_manifests_fail(self):
        paths = [FIXTURES / "invalid" / (name + ".yaml") for name in INVALID]
        result = check_jsonschema(SCHEMAS["1.0"], paths)
        self.assertNotEqual(result.returncode, 0)
        reported = {line.split("::", 1)[0].strip() for line in result.stdout.splitlines() if "::" in line}
        self.assertEqual(reported, {str(path) for path in paths})
        paths = [FIXTURES / "v2/invalid" / (name + ".yaml") for name in V2_INVALID]
        result = check_jsonschema(SCHEMAS["2.0"], paths)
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
