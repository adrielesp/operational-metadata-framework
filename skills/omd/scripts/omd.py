#!/usr/bin/env python3
"""Structurally validate and flatten OMD 1.0, 1.1 and 2.0 manifests."""
import argparse
import json
import re
import sys
from pathlib import Path

try:
    import yaml
    from jsonschema import Draft202012Validator
except ImportError as exc:
    sys.exit(f"Missing dependency: {exc.name}. Use PyYAML and jsonschema.")


class UniqueLoader(yaml.SafeLoader):
    pass


def unique_mapping(loader, node):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node)
        if not isinstance(key, str):
            raise ValueError("YAML mapping keys must be strings")
        if key in result:
            raise ValueError(f"Duplicate YAML key: {key}")
        result[key] = loader.construct_object(value_node, deep=True)
    return result


UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)


def render_aws(tags):
    """Check the derived OMD map against common AWS resource tag limits."""
    if len(tags) > 50:
        raise ValueError(f"AWS received {len(tags)} OMD tags, maximum 50")
    for key, value in tags.items():
        for field, text, limit in (("key", key, 128), ("value", value, 256)):
            if len(text) > limit:
                raise ValueError(f"AWS {key}: {field} has {len(text)} characters, maximum {limit}")
            if text.lower().startswith("aws:"):
                raise ValueError(f"AWS {key}: {field} uses reserved prefix aws:")
            for char in text:
                if not (char.isalnum() or char in " _.:/=+-@"):
                    raise ValueError(f"AWS {key}: invalid {field} character U+{ord(char):04X}")
    return tags


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["validate", "flatten", "render", "otel-env"])
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--organization")
    parser.add_argument("--environment", help="Expected environment for render or otel-env")
    parser.add_argument(
        "--schema-root", type=Path,
        help="Framework schema directory containing v1/, v1.1/ and v2/",
    )
    parser.add_argument("--target", choices=["aws"], help="Cloud target for render")
    args = parser.parse_args()
    if args.command == "render" and not args.target:
        parser.error("render requires --target")
    if args.command != "render" and args.target:
        parser.error("--target applies only to render")
    try:
        manifest = yaml.load(args.manifest.read_text(), Loader=UniqueLoader)
        version = manifest.get("schema-version") if isinstance(manifest, dict) else None
        schemas = {"1.0": "omd.schema.json", "1.1": "omd-1.1.schema.json", "2.0": "omd-2.0.schema.json"}
        if not isinstance(version, str) or version not in schemas:
            raise ValueError("schema-version: expected '1.0', '1.1' or '2.0'")
        if args.schema_root is None:
            schema_path = Path(__file__).resolve().parents[1] / "references" / schemas[version]
        else:
            directory = {"1.0": "v1", "1.1": "v1.1", "2.0": "v2"}[version]
            schema_path = args.schema_root.resolve() / directory / "omd.schema.json"
        if not schema_path.is_file():
            raise ValueError(f"OMD schema file not found: {schema_path}")
        if args.command == "validate":
            print(f"OMD schema file found: {schema_path}")
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        errors = sorted(Draft202012Validator(schema).iter_errors(manifest), key=lambda e: tuple(map(str, e.absolute_path)))
        if errors:
            for error in errors:
                path = ".".join(map(str, error.absolute_path)) or "<root>"
                print(f"{path}: {error.message}", file=sys.stderr)
            return 1
        if args.command == "validate":
            print(f"PASS: OMD v{version} structural validation. Contextual and catalog checks remain separate.")
            return 0
        if not args.organization or not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?", args.organization):
            parser.error(f"{args.command} requires a valid centrally configured --organization")
        if args.command == "otel-env":
            metadata = manifest["metadata"]
            if not args.environment or metadata["deployment"]["environment"] != args.environment:
                parser.error("Manifest environment does not match deployment target or target is missing.")
            attrs = {
                "service.name": metadata["workload"]["service"],
                "service.namespace": metadata["workload"]["application"],
                "deployment.environment.name": args.environment,
                f"{args.organization}.workload.owner": metadata["workload"]["owner"],
                f"{args.organization}.cost.cost-center": metadata["cost"]["cost-center"],
            }
            print(",".join(f"{key}={attrs[key]}" for key in sorted(attrs)))
            return 0
        tags = {
            f"{args.organization}:{namespace}:{attribute}": value
            for namespace, attributes in manifest["metadata"].items()
            for attribute, value in attributes.items()
        }
        for key, value in manifest.get("custom-tags", {}).items():
            tags[f"{args.organization}:custom:{key}"] = value
        if args.command == "render":
            if not args.environment or manifest["metadata"]["deployment"]["environment"] != args.environment:
                raise ValueError("Manifest environment does not match deployment target or target is missing.")
            tags = render_aws(tags)
            print(f"PASS: {schema_path} validated. Rendered {len(tags)} AWS tags.", file=sys.stderr)
        print(json.dumps(tags, indent=2, sort_keys=True))
        return 0
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f"Validation failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
