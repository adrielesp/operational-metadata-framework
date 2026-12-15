# Render OMD tags for AWS

Run from the framework root with Python 3, PyYAML and jsonschema installed.
The sample targets prod and renders 12 tags without AWS credentials.

```sh
python3 skills/omd-v1/scripts/omd.py render examples/custom-tags/omd.yaml \
  --organization sodapopco --environment prod --target aws --schema-root schema
```

For CI, use an approved framework checkout for both the script and schema root.
Supply the independently configured deployment environment, organization and
one manifest path. Stop on a nonzero exit. Capture stdout as JSON only on success.
Status and errors go to stderr. The ASG example invokes the same command through
its external data source and decodes the result as a Terraform tag map.

The renderer validates the manifest, checks the deployment target and measures
the full key including its prefix. The AWS profile allows 50 OMD tags, 128
characters per key and 256 per value. It accepts letters, numbers, ordinary
spaces and `_.:/=+-@`. It rejects the reserved `aws:` prefix on keys and
values. Invalid input fails the entire render. Values are preserved.

Use `validate` for structural checks or `flatten` for the original projection.
The AWS profile covers the OMD map. Check service-specific rules, conflicting
overrides and the combined count again on the effective resource tags.

[General AWS tag guidance](https://docs.aws.amazon.com/tag-editor/latest/userguide/best-practices-and-strats.html)
and [Auto Scaling tag restrictions](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-tagging.html).
