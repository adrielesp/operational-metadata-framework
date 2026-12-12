# OMD 1.1 — Self-service custom tags

This additive contract inherits [OMD 1.0](omd-v1.md) except for the version, root fields and transformation below. Use the [1.1 schema](../schema/v1.1/omd.schema.json). Consumers MUST select by exact quoted version and reject unsupported versions. Existing 1.0 manifests need no changes.

A 1.1 document MUST declare `schema-version: "1.1"` and retain the same strict `metadata` object. The only additional root field is optional `custom-tags`, a flat mapping. Omission and an empty map produce no additional tags.

```yaml
custom-tags:
  feature: stock-alerts
  release-track: canary
```

Teams choose keys and meanings without central review. Keys MUST start with a lowercase ASCII letter and use lowercase letters, digits and single internal hyphens. Values MUST be nonblank single-line strings without tabs; quote numbers, dates and boolean-like strings. Duplicate keys, nulls and nested structures are invalid. Never include secrets, personal information or sensitive data.

Producers MUST preserve values and derive `<organization>:custom:<key>` using trusted configuration. For example, `feature` becomes `sodapopco:custom:feature`. This namespace is reserved for extensions; no team may supply a fully qualified key. The same custom key may have different meanings across workloads.

Apply these workload-wide defaults alongside governed tags on supported resources. Keep resource-specific tags in IaC. Integrations MUST reject conflicting values and check the final combined tags against target-specific limits before deployment. Do not silently truncate or drop tags. Structural validation alone cannot check resource limits.

Custom tags do not automatically enter telemetry, establish entitlements or change the governed vocabulary. Upgrade validators and integrations before opting in. Older tools must not silently ignore custom tags.
