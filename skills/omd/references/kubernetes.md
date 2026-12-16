# Kubernetes / EKS: OMD integration

## Select the input

Keep AWS infrastructure tags separate from Kubernetes object metadata. Identify the namespace, workload object and pod template that actually need metadata.

## Apply the metadata

Use an organization-approved, reversible key mapping; do not paste colon-separated AWS keys into labels. Use labels only for suitable label values and annotations for longer descriptive values. Do not introduce mutable ownership or billing metadata into workload selectors.

## Verify coverage

Render the manifests and inspect both object metadata and pod-template metadata. Check key/value validity and mapping collisions. Do not claim cluster resources or AWS billing tags are covered by pod labels.
