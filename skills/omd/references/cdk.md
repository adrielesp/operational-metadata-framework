# AWS CDK: OMD integration

## Select the input

Load validated metadata for the intended stack and environment at synthesis time. Derive governed tags from the manifest, not CDK construct IDs or stack names.

## Apply the metadata

Iterate over the map with Tags.of(scope).add(key, value) in TypeScript, or the language equivalent. Pick the narrowest scope that owns all intended resources; inspect separate stages, nested stacks, exclusions, and higher-priority tag operations. Do not tag unrelated constructs to achieve coverage.

## Verify coverage

Synthesize without deploying. Compare expected tags with tag properties on owned resources in each emitted CloudFormation template. Test a taggable child and an unrelated sibling. Distinguish missing tags from unsupported resources and deployment-time values.
