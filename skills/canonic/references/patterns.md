# Choose a minimal pattern

These are composable options, not a required taxonomy. Adapt from ICM (Van Clief and McDermott); existing effective designs take precedence.

| Primitive | Use |
| --- | --- |
| Sequence | Ordered transformations, explicit inputs/outputs and checks. |
| Collection | Repeated records or notes with a consistent shape. |
| Catalog | Small routing file or derived index pointing to authoritative content. |

| Pattern | Repeating unit / result | Smallest useful design |
| --- | --- | --- |
| Pipeline | Run / deliverable | Ordered steps with durable handoffs; review at expensive or risky transitions. |
| Record library | Client, case, project or session | Collection with local status and an index if needed. |
| Knowledge bundle | Ideas and evidence | Raw sources separate from linked concepts, claims and artifact plans; load evidence on demand. |
| Organization map | Team, process or asset | Owners, inputs/outputs, governance, real current process and candidate improvements; do not mistake proposed automation for live. |
| System map | A body of work that changes | Source-linked objects/processes and selective change-impact routes. |

Use a single saved instruction or existing entry point when enough. Nest patterns only when required. Shared rules have one authoritative home; keep reusable blank templates apart from instances. Metadata is valuable only if queried or used for checks. Use generated indexes for growing collections; small catalogs may remain manual. Do not create speculative folders. If file-based routing cannot meet concurrency, transactional state, latency, security or dynamic branching requirements, use the appropriate code/service architecture instead.

For discovery, identify the recurring unit, actual workflow and pauses, stable vs per-run material, output, consumers and decision-changing unknowns. Extract the existing workflow before prescribing a form. For independent parallel work, isolate contexts and define integration/checks; for tightly coupled sequential work, prefer simpler orchestration unless measurement suggests otherwise.

Source: [ICM Architect forms](https://github.com/RinDig/icm-architect/blob/main/references/forms.md); [Google Research on scaling agent systems](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/).
