# Architecture Overview

> Contributor-facing architectural map (`working-rules-skill` C23 / Chapter 18 §18.3).
> Keep this document concise (≤2 pages), accurate, and completely free of secrets or private server details (§10.3).

## 1. System Map & Capabilities
Brief 2–3 sentence summary of what the system does and how data/control flows end to end.

| Module / Directory | Responsibility (one sentence) | Public Entry Surface |
|--------------------|-------------------------------|----------------------|
| `src/<capability>/` | Handles ... | `index.ts` / `__init__.py` |

## 2. Layering & Dependency Rules (§17.1–§17.2)
- **Allowed direction**: Presentation (`ui` / `routes` / `cli`) -> Domain / Use Cases (`core` / `domain`) <- Infrastructure Adapters (`adapters` / `infra`).
- **Forbidden imports**: Domain modules never import UI frameworks, raw HTTP objects, database drivers, or vendor SDKs directly; modules never import another module's internal files outside its public entry point.

## 3. Core Invariants (Must Hold Across All Changes)
- **Configuration & state**: Single source of truth at `...`; refresh boundary is `...` (C19).
- **Encoding, time & precision**: Explicit UTF-8 text I/O; UTC timestamps at storage/wire boundaries; exact types for monetary/quota values (§6.6.6).
- **Concurrency & resilience**: Explicit timeouts on outbound calls; retries restricted to idempotent operations (§6.6.5).

## 4. How to Add a New Capability Without Merge Conflicts (§18.1)
1. Create a self-contained folder under `...` implementing the `...` contract.
2. Register the module descriptor in `...` (keep entries sorted alphabetically to avoid Git merge conflicts).
3. Add unit + boundary contract tests under `...` using the local stub/fixture harness (zero live secrets required).
4. Run the single check command documented in `CONTRIBUTING.md`.
