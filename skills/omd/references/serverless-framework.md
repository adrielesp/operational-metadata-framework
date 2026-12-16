# Serverless Framework: OMD integration

## Select the input

Resolve the service and stage, then load the validated tag map via the service configuration or its packaging wrapper. Verify the selected stage matches the manifest environment.

## Apply the metadata

For AWS, distinguish provider.stackTags from provider.tags; neither alone proves complete coverage. Supply the same map to the applicable settings and explicit tag properties on custom resources where necessary. Check plugin-generated resources too.

## Verify coverage

Package without deploying and inspect generated CloudFormation templates plus the resolved stack-tag inputs. Check functions, generated infrastructure and custom resources separately; do not claim stack-level propagation from template inspection alone.
