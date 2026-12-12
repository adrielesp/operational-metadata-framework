# Design principles

1. **Intent before convention.** Every attribute must answer a practical operational, financial or governance question. Do not introduce fields solely because another standard uses them.
2. **One source of truth.** Developers maintain one complete manifest per workload/environment target. Integration code derives metadata deterministically from it, avoiding redundant per-key mappings.
3. **Controlled semantics.** Governed namespaces, keys and enumerations are centrally defined. Use stable catalog-backed identifiers; avoid free-form display names, personal information and secrets.
4. **Separate concerns.** Business affiliation, product, technical workload, financial owner, operational owner and provisioning authority express different relationships. Do not conflate them.
5. **Validate before deployment.** Structural validation rejects malformed or unauthorized metadata; contextual and organizational-catalog checks remain separate. Local hooks provide feedback, CI is the enforceable gate.
6. **Portable contract, native integrations.** Keep the core cloud-neutral. Respect the semantics, syntax, limits and propagation mechanics of each platform; document reversible mappings and exceptions.
7. **Stable metadata, dynamic audit evidence.** Tags describe durable workload properties; deployment actors, change events and incident severity belong in audit or operational records. Do not duplicate native cloud attributes without a compelling consumer.
8. **Honest cost attribution.** Tags identify ownership and cost pools; measured consumption allocates genuinely shared costs. Preserve unallocated usage visibly instead of manufacturing attribution.
9. **Incremental adoption.** Start with the useful baseline and simple tooling. Pilot, test and measure coverage before introducing stronger enforcement or extra governance domains.
10. **Explicit evolution.** Keep ratified versions stable. Propose changes with rationale, compatibility analysis and executable tests. Make the specification, schema, examples and integration behavior agree.

11. **Metadata privacy.** Exclude secrets, credentials, personally identifiable information, and sensitive business data from OMD metadata. Use fictional identifiers and configurations in illustrative examples and tests; legitimate internal operational metadata remains appropriate for secured organizational use.

Prefer simple, transparent, reproducible solutions over unnecessary abstraction. Document limitations, not just happy paths.

**Guidance is not enforcement.** Maintain one centrally versioned skill with focused platform references. Automate metadata discovery and unambiguous repairs, request missing facts, and enforce the contract independently of agent behavior through centrally controlled checks.

**Guardrails, not a choke point.** Keep the governed baseline small. Reserve capacity for team-defined tags. Automate technical checks, never require a ticket or central vocabulary change for ordinary custom tags.
