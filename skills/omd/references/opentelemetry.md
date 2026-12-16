# OpenTelemetry: OMD integration

## Select the input

Determine which workload emits the signal and which SDK, collector or resource detector owns resource attributes. Reuse the validated workload identity.

## Apply the metadata

Map the service identity to service.name and the deployment environment to deployment.environment.name when consistent with the adopted semantic convention version. Use documented organization attributes for other approved fields; do not copy all tags into metric dimensions.

## Verify coverage

Inspect a locally captured or test-exported signal. Check final resource attributes after processor precedence, and review metric cardinality and privacy separately. Metadata identifies usage; it does not itself measure shared compute consumption.
