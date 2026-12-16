# AWS CloudFormation: OMD integration

## Select the input

Generate stack deployment inputs from the validated map; do not expect a CloudFormation template to read local omd.yaml directly.

## Apply the metadata

Pass stack tags through the deployment wrapper. Check propagation per resource type. Where explicit tagging is needed, render the same entries into the documented resource property and shape; preserve unrelated tags. Inspect nested templates separately.

## Verify coverage

Review rendered templates and stack inputs together. A tag on the stack alone is not evidence every child receives it. Record which resources rely on documented propagation, which have explicit tags, and which remain unverified.
