# Pulumi: OMD integration

## Select the input

Read the validated map for the selected Pulumi stack. Check which provider package and provider instances the program actually uses before selecting a tagging mechanism.

## Apply the metadata

For an AWS provider with default tag support, configure the map on each applicable provider instance. For other providers or non-inheriting resources, pass the map through the resource’s supported tag input. Check component children and explicit providers separately.

## Verify coverage

Inspect preview output for intended changes and compare exposed effective tags with the manifest. Do not equate Pulumi stack metadata with cloud resource tags. Record computed or hidden values as unverified rather than running an update.
