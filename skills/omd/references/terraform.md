# Terraform / OpenTofu: OMD integration

## Select the input

Read the selected workload/environment manifest relative to a stable module path, not the caller’s working directory. Require one explicit selection and an independently configured target environment; verify they match before deriving tags. Never fall back or merge manifests. Validate first; flatten only the nested metadata groups with the trusted organization prefix. Do not maintain a second list of OMD keys in locals.

## Apply the metadata

On AWS, feed the resulting map into default_tags on each relevant provider configuration, including aliases. Confirm which provider child modules receive. For a supported resource that does not inherit defaults, use its resource-specific tag or propagation mechanism with the same map; do not silently override governed values.

## Verify coverage

Inspect a saved plan using the matching CLI’s show -json. Compare effective tags (tags_all where exposed) or resource-specific tag blocks to the expected map. Test a default-tagged resource and an explicit-tag exception. Unknown values are unverified, not passes; keep plan artifacts private.

For 2.0 and 1.1 also derive `<organization>:custom:<key>` from root custom-tags and combine with the baseline before applying defaults or explicit tags.
