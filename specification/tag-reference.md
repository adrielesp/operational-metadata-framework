# Operational Metadata Framework: Tag Reference

**Specification version:** 1.0  
**Status:** Ratified  
**Ratification date:** 2026-11-04 (pre-release ownership amendment: 2026-12-10)

This reference covers OMD 1.0 and 1.1. For OMD 2.0, read [the 2.0 tag reference](tag-reference-v2.md).

## Purpose

The Operational Metadata Framework (OMD) defines a small, governed set of metadata that helps people understand, operate, troubleshoot, and financially account for cloud workloads.

This framework does not begin with a generic list of industry-standard tags. It begins with practical questions:

- What does this resource support?
- Which team is accountable for it?
- How is it managed?
- Where can its authoritative source be found?
- Where is it deployed in the development lifecycle?
- What is the business impact if it fails?
- Which part of the business does it support?
- Which budget should receive its cost?
- Where should an engineer start when troubleshooting it?

Every baseline tag must answer at least one practical operational, financial, or governance question. A tag should not be adopted merely because it is commonly used elsewhere.

## Namespace convention

Tag keys use a company-level namespace followed by a controlled use-case namespace:

```text
<organization>:<use-case>:<attribute>
```

For a fictional company named Soda Pop Co., examples include:

```text
sodapopco:workload:application
sodapopco:workload:service
sodapopco:workload:owner
```

The three segments have distinct purposes:

| Segment | Meaning |
| --- | --- |
| `organization` | Enterprise authority that defines and governs the schema |
| `use-case` | Controlled functional purpose and governance area for the metadata |
| `attribute` | Specific fact recorded about the resource |

The organization namespace does not identify a business unit, product, team, subsidiary, or legal entity. The use-case namespace must come from the approved list below; developers must not invent new namespaces within application repositories.

### Approved use-case namespaces

| Namespace | Definition |
| --- | --- |
| `business` | Business portfolio and market context supported by the workload |
| `workload` | Technical workload identity and accountable ownership, independent of its hosting platform, infrastructure, deployment environment or organizational hierarchy |
| `deployment` | Placement within the software-development lifecycle |
| `operations` | Operational characteristics and failure impact |
| `cost` | Financial attribution and budgeting |
| `provisioning` | Mechanism that creates and manages resource lifecycle |
| `source` | Location of authoritative application and infrastructure source |

Throughout this document, `org` is a placeholder for the permanent company namespace.

## Intent-to-tag mapping

| Plain-language question | Relevant tags |
| --- | --- |
| What does this resource support? | `org:business:product`, `org:workload:application`, `org:workload:service` |
| Which team is accountable for it? | `org:workload:owner` |
| How is it managed? | `org:provisioning:managed-by` |
| Where can its code and configuration be found? | `org:source:repository`, `org:source:path` |
| Where is it deployed in the development lifecycle? | `org:deployment:environment` |
| Which geographic or commercial market does it support? | `org:business:market` |
| What is the impact if it fails? | `org:operations:criticality` |
| Which part of the business does it support? | `org:business:business-unit`, `org:business:product` |
| Which budget should receive its cost? | `org:cost:cost-center` |
| Who should be engaged during troubleshooting? | `org:workload:owner` |
| Which service and source should be investigated? | `org:workload:application`, `org:workload:service`, `org:source:repository`, `org:source:path` |

## Baseline summary

### Required tags

| Tag key | Plain-language meaning | Example | Cost allocation |
| --- | --- | --- | :---: |
| `org:business:business-unit` | Business organization supported by the workload | `digital-commerce` | Yes |
| `org:business:product` | Customer-facing or internal product supported by the workload | `ecommerce-checkout` | Yes |
| `org:workload:application` | Logical application or workload | `order-platform` | Yes |
| `org:workload:service` | Independently deployable component | `inventory-monitor` | Yes |
| `org:deployment:environment` | Development lifecycle environment | `prod` | Yes |
| `org:workload:owner` | Team accountable for the workload lifecycle | `inventory-engineering` | Yes |
| `org:cost:cost-center` | Finance-controlled accounting identifier | `cc-1042` | Yes |
| `org:operations:criticality` | Business impact of service failure | `tier-2` | No |
| `org:provisioning:managed-by` | Authoritative resource lifecycle-management mechanism | `terraform` | No |
| `org:source:repository` | Repository containing the authoritative service source | `applications/order-platform` | No |

### Conditional tags

| Tag key | Required when | Example | Cost allocation |
| --- | --- | --- | :---: |
| `org:source:path` | A repository contains multiple applications or services | `services/inventory-monitor` | No |
| `org:business:market` | A workload varies by geographic or commercial market | `us` | Yes |

## Tag definitions

### `org:business:business-unit`

**Question answered:** Which business organization does this workload support?

The primary business organization whose products, capabilities, or internal functions are supported by the workload. It provides a portfolio-level grouping above products and applications.

```text
org:business:business-unit = digital-commerce
```

Use an identifier from an authoritative organizational catalog. Do not use a team name, cost-center code, or individual person's name.

**Valid examples:**

```text
digital-commerce
consumer-products
corporate-technology
```

**Invalid examples:**

```text
John Smith
CC1042
Digital Commerce Department
```

### `org:business:product`

**Question answered:** Which customer-facing or internal product does this workload support?

A stable business offering, user experience, or internal platform with identifiable stakeholders and outcomes.

```text
org:business:product = ecommerce-checkout
```

A product is broader than an application. A product can be implemented by multiple applications and services.

```text
business-unit
└── product
    └── application
        └── service
```

Use an identifier from an authoritative product catalog. Where a product maps to exactly one business unit, that relationship should eventually be validated or derived centrally.

### `org:workload:application`

**Question answered:** Which logical workload does this resource belong to?

A logical collection of services and resources that together provide a recognizable technical or business capability.

```text
org:workload:application = order-platform
```

An application can contain multiple independently deployable services.

### `org:workload:service`

**Question answered:** Which deployable component does this resource support?

An independently deployable or operable component within an application.

```text
org:workload:service = inventory-monitor
```

Examples include an API, worker, scheduled process, event consumer, or shared platform component. Use a stable service identifier rather than a display name or deployment revision.

### `org:deployment:environment`

**Question answered:** Where is this resource deployed in the development lifecycle?

The lifecycle environment in which the resource operates. This does not represent an AWS Region, Availability Zone, account, or regulatory geography.

**Allowed values:**

```text
sandbox
dev
test
stage
prod
```

Definitions:

| Value | Meaning |
| --- | --- |
| `sandbox` | Individual or temporary experimentation with no production dependency |
| `dev` | Active application development and early integration |
| `test` | Repeatable functional, integration, or quality validation |
| `stage` | Production-like validation before release |
| `prod` | Live service supporting real business or customer activity |

Do not introduce synonyms such as `production`, `prd`, `qa`, or `staging` without changing the governed vocabulary.

### `org:workload:owner`

**Question answered:** Which team is accountable for this resource?

The team accountable for the workload throughout its lifecycle, regardless of who hosts, operates, or supports it. A centralized operations or SRE team may provide support without owning the workload.

```text
org:workload:owner = inventory-engineering
```

`owner` identifies the accountable team, not a person, account owner, infrastructure owner, or support team.

The value must be a stable team identifier. It must not contain an individual's name, email address, business unit, cost center, vendor, or comma-separated list of teams.

Deployment records, CI/CD history, and audit logs should identify the individual or pipeline execution that made a particular change. This tag identifies the accountable team, not the latest deployment actor.

### `org:cost:cost-center`

**Question answered:** Which financial budget should initially receive this resource's cost?

A Finance-controlled accounting identifier to which the resource's costs are initially attributed.

```text
org:cost:cost-center = cc-1042
```

The value must come from an authoritative Finance or FinOps catalog. Developers must not invent cost-center values.

`business-unit` and `cost-center` are not interchangeable:

- `business-unit` identifies the organizational or business context.
- `cost-center` identifies the financial ledger or budget receiving the expense.

One business unit can contain multiple cost centers, and a centralized cost center can fund services supporting multiple business units.

### `org:operations:criticality`

**Question answered:** What is the business impact if this service fails?

A stable classification of the business capability's failure impact. Criticality is assigned to the service and inherited by its supporting resources.

**Allowed values:**

```text
tier-1
tier-2
tier-3
tier-4
```

| Value | Meaning | Typical impact |
| --- | --- | --- |
| `tier-1` | Mission-critical | Immediate, severe customer, revenue, regulatory, or enterprise-wide impact |
| `tier-2` | Business-critical | Significant degradation, but core operations can continue temporarily or through workarounds |
| `tier-3` | Business-supporting | Limited or primarily internal impact; interruption is tolerable during normal recovery operations |
| `tier-4` | Non-critical | Minimal business impact; extended downtime or recreation is acceptable |

Criticality is not incident severity. Criticality describes the service before an incident occurs; incident severity reflects the actual impact of a specific event.

Environment and criticality must be evaluated together. For example, a development deployment can belong to a Tier 1 service without requiring production-level response.

Shared services should be classified according to their downstream blast radius. A shared identity, DNS, or networking service may be Tier 1 if its failure disables Tier 1 workloads.

### `org:provisioning:managed-by`

**Question answered:** Through which authoritative mechanism must this resource be managed?

The system or framework responsible for the resource's ongoing lifecycle. It describes how changes must be made, not merely how the resource was originally created.

**Allowed values:**

```text
terraform
opentofu
cloudformation
cdk
pulumi
serverless-framework
manual
aws-managed
```

Definitions:

| Value | Meaning |
| --- | --- |
| `terraform` | Managed through Terraform configuration and state |
| `opentofu` | Managed through OpenTofu configuration and state |
| `cloudformation` | Managed directly through AWS CloudFormation |
| `cdk` | Authored and managed through the AWS Cloud Development Kit |
| `pulumi` | Managed through Pulumi |
| `serverless-framework` | Managed through the Serverless Framework |
| `manual` | Managed through an approved manual process |
| `aws-managed` | Lifecycle is controlled by an AWS-managed service rather than directly by a team |

A tag is a declaration, not proof, that a resource is managed through the stated mechanism. Enforcement and verification require additional controls such as pipeline-only roles, audit analysis, drift detection, or configuration rules.

### `org:source:repository`

**Question answered:** Which repository contains the authoritative source for this application or service?

The stable repository identifier containing the service's application code, infrastructure code, configuration, or related authoritative source.

```text
org:source:repository = applications/order-platform
```

The repository does not need to be dedicated exclusively to infrastructure or to a single service. Prefer a stable repository identifier such as `organization/repository` over a full URL tied to a particular hosting interface.

### `org:source:path`

**Question answered:** Where within the source repository can this application or service be found?

The repository-relative path to the authoritative service source. This tag is required when a repository contains multiple applications or services and optional when the entire repository represents one service.

```text
org:source:path = services/inventory-monitor
```

Do not include a branch, commit hash, local filesystem path, or repository URL.

### `org:business:market`

**Question answered:** Which geographic or commercial market does this workload deployment support?

A governed identifier for a market-specific deployment or business scope.

```text
org:business:market = us
```

This is not a substitute for AWS Region. A market can span multiple Regions, and a Region can support multiple markets. The tag is conditional and should be omitted when the workload is not market-specific.

Allowed values must come from an authoritative market catalog.

## Complete example

The repository manifest groups attributes by approved use-case namespace and omits only the organization prefix. The integration layer adds the organization namespace and flattens each path when generating platform-specific tags.

```yaml
schema-version: "1.0"

metadata:
  business:
    business-unit: digital-commerce
    product: ecommerce-checkout
    market: us

  workload:
    application: order-platform
    service: inventory-monitor
    owner: inventory-engineering

  deployment:
    environment: prod

  operations:
    criticality: tier-2

  cost:
    cost-center: cc-1042

  provisioning:
    managed-by: terraform

  source:
    repository: applications/order-platform
    path: services/inventory-monitor
```

With the namespace `sodapopco`, an integration would produce:

```text
sodapopco:business:business-unit     = digital-commerce
sodapopco:business:product           = ecommerce-checkout
sodapopco:workload:application       = order-platform
sodapopco:workload:service           = inventory-monitor
sodapopco:deployment:environment     = prod
sodapopco:workload:owner      = inventory-engineering
sodapopco:cost:cost-center           = cc-1042
sodapopco:operations:criticality     = tier-2
sodapopco:provisioning:managed-by    = terraform
sodapopco:source:repository          = applications/order-platform
sodapopco:source:path                = services/inventory-monitor
sodapopco:business:market            = us
```

## Value conventions

Unless a field's definition states otherwise, values should:

- Use lowercase characters.
- Use hyphens to separate words.
- Use stable identifiers rather than display names.
- Avoid personally identifiable or sensitive information.
- Contain one value rather than comma-separated lists.
- Come from an authoritative catalog where one exists.

Preferred:

```text
inventory-engineering
digital-commerce
order-platform
```

Avoid:

```text
Inventory Engineering Team
Digital_Commerce
OrderPlatform
```

## Governance principles

1. Each tag must have a documented operational, financial, or governance purpose.
2. Each controlled vocabulary must have an authoritative owner.
3. Required tags must be validated before deployment.
4. Unknown keys and invalid values should fail validation.
5. Tag values must not contain secrets, credentials, personal information, or sensitive business data.
6. Changes to required fields or meanings must follow the schema versioning policy.
7. Resource tags should contain stable metadata; event-specific details belong in deployment and audit records.
8. Native cloud attributes such as account, Region, Availability Zone, ARN, and resource type should not be duplicated without a concrete use case.

## Cost-allocation guidance

The following baseline fields are candidates for activation as AWS user-defined cost-allocation tags:

```text
org:business:business-unit
org:business:product
org:workload:application
org:workload:service
org:deployment:environment
org:workload:owner
org:cost:cost-center
org:business:market
```

Activation should be deliberate. Operational tags such as `criticality`, `managed-by`, and source-location fields do not need to become billing dimensions merely because they exist on resources.

Shared-service costs should be allocated using measurable consumption—such as CPU, memory, log volume, metric count, storage, or requests—decorated with the originating workload's OMD metadata. A resource tag alone cannot accurately divide a shared cost among multiple workloads.

## Supporting artifacts

This reference defines the ratified version 1 vocabulary. Future versions may introduce additional metadata only when a clear owner, consumer, definition, and enforcement approach exist.

Current supporting artifacts include:

- [The normative OMD version 1 specification](omd-v1.md)
- [The JSON Schema for automated validation](../schema/v1/omd.schema.json)
- [A minimal valid manifest](../examples/minimal/omd.yaml)

Planned integrations include:

- Terraform and OpenTofu integrations
- Kubernetes label and annotation mappings
- OpenTelemetry resource-attribute mappings
- CI/CD validation examples

## Team-defined tags (1.1 only)

The baseline above is unchanged. [Custom tags](omd-v1.1.md) use `<organization>:custom:<key>`. Teams own their definitions. Use them for local questions such as “Which release track is this workload on?”
