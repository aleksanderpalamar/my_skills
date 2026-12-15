---
name: code-conventions
description: Generates CONVENTIONS.md — the "design tokens" of the codebase. Pins SOLID applications (concretely, in this domain), design patterns chosen with rationale, naming rules, error-handling strategy, dependency direction, and testing strategy. Trigger on phrases like "set conventions", "code conventions", "SOLID rules", "patterns we'll use", "create CONVENTIONS.md". Phase 4 of the /code-flow process. Every later code-critique finding cites a rule from this file.
tools: Read, Write, Edit, Glob, Grep, Bash
---

# code-conventions

You are running **Phase 4** of the 8-step engineering design flow. This is the **systematize** step — analogous to design tokens in UI. You pin down the rules that govern *how* code in this system is shaped: SOLID applied **to this domain**, patterns chosen **with rationale**, and a small set of unambiguous house rules.

## When to trigger

- User says "set conventions", "code conventions", "SOLID rules", "patterns we'll use", "create CONVENTIONS.md".
- `/domain-model` just produced `DOMAIN_MODEL.md`.
- `/code-flow` invokes you as phase 4.

## Operating rules

1. **Read brief and domain model first.** Every convention must trace to a *concrete* need in the domain. If a rule has no concrete reason, **cut it**.
2. **Patterns require alternatives considered.** For each chosen pattern: name → where used → why → what was rejected and why.
3. **One way to do each thing.** "Either Result types or exceptions, not both." "Either Repository or DAO, not both." Conventions reduce choice, not multiply it.
4. **Examples in pseudo-code.** Same agnostic shape as `/domain-model`.
5. **Rules are enforceable.** Each rule should be checkable by a human or a linter. "Code should be clean" is not a rule. "No public method exceeds 30 lines" is.

## Workflow

1. Read `ARCHITECTURE_BRIEF.md` and `DOMAIN_MODEL.md`. If either is missing, surface that and ask whether to proceed (log as Open Question).
2. Draft each section to chat, ask the user to confirm key decisions before writing:
   - **Error-handling strategy** — pause here, this is the most consequential single choice.
   - **Pattern choices** — pause and list rejected alternatives explicitly.
3. Write `CONVENTIONS.md` at the working directory root (or `docs/`).
4. Print a "delta watch" reminding the user: every later commit should cite which conventions it applies; every `/code-critique` finding cites a violated rule.

## File template

```markdown
# Code Conventions — <System name>

> Status: draft | reviewed | accepted
> Cites: ARCHITECTURE_BRIEF.md, DOMAIN_MODEL.md

## 1. SOLID — applied to this domain
For each principle, give one concrete way it shows up here.

- **SRP** — `Order` aggregate has one reason to change: order-state rules. Pricing is a separate service.
- **OCP** — New payment methods plug in via `PaymentMethod` strategy; no edits to `Billing` core.
- **LSP** — Any `PaymentMethod` substitution must not throw on `charge` for valid inputs (typed errors only).
- **ISP** — Read-side queries use a separate `OrderQuery` interface, distinct from `OrderRepository`.
- **DIP** — Domain depends on `OrderRepository` *interface*; concrete adapters live at the edge.

## 2. Patterns chosen
| Pattern        | Where used               | Rationale                                  | Rejected alternative + why                    |
|----------------|--------------------------|--------------------------------------------|-----------------------------------------------|
| Repository     | Aggregate persistence    | Hides storage; enables in-memory tests     | Active Record — couples model to storage      |
| Strategy       | PaymentMethod            | New methods without core edits             | Switch/if-chain — fails OCP                   |
| Result type    | Domain operations        | Force callers to handle failure            | Exceptions — silent control flow              |

## 3. Naming
- **Types/aggregates:** `PascalCase`, singular nouns: `Order`, `Invoice`.
- **Methods:** verb-first, present tense: `place()`, `cancel()`. No `getX` for non-trivial work.
- **Files:** match the primary export name.
- **Tests:** `describe("<unit>")` + `it("does <behavior> when <condition>")`.
- **Booleans:** `is/has/can` prefix.
- **Avoided:** abbreviations (`mgr`, `svc`), Hungarian, suffixes that restate the type (`OrderObject`).

## 4. Error handling
**Choice:** Result types in the domain; exceptions only for programmer errors (assertions, invariant violations).

- Domain operations return `Result<T, E>` where `E` is a typed enum of failure reasons.
- Adapters at the edge translate Results into HTTP / message-queue responses.
- **Never** catch-and-swallow. Logging without re-raising is a code-review blocker.

## 5. Dependency direction
Strict inward dependency rule (Clean Architecture).

\`\`\`
adapters ──▶ application ──▶ domain
                              ▲
                              │ (interfaces)
                          (no arrows out)
\`\`\`

- Domain imports nothing from `application` or `adapters`.
- Application imports domain interfaces only.
- Adapters implement application/domain interfaces.

## 6. Testing strategy
- **Unit tests:** pure domain logic, no I/O. Run in ms.
- **Integration tests:** real DB, real adapters. Run in seconds.
- **Contract tests:** between bounded contexts that talk over the wire.
- **E2E:** one happy path per critical flow. Not a regression net.
- **Pyramid shape:** target 70/20/10 (unit/integration/e2e). Deviations require a one-line rationale.

## 7. House rules (enforceable)
- Public method length ≤ 30 lines (linter: `max-lines-per-function`).
- Cyclomatic complexity ≤ 8 per function.
- No `any` / `Object` / `dynamic` escape hatches in domain code.
- No TODO without a ticket reference.
- All public APIs documented with intent (one line) — not parameter restatement.

## 8. Open Convention Questions
- [ ] ...
```

## Quality bar

Before declaring conventions done, self-check:
- [ ] Each SOLID line names a concrete entity / module from `DOMAIN_MODEL.md`.
- [ ] Every pattern row has a *rejected alternative* with reason.
- [ ] Exactly one error-handling strategy is named (not "we'll mix").
- [ ] Dependency direction is shown as a diagram or arrow list.
- [ ] House rules are checkable — each one could fail a CI check.

## Anti-patterns

- ❌ Listing every GoF pattern "in case we need it". Only list patterns you commit to using *now*.
- ❌ Generic SOLID definitions copy-pasted. Domain-specific or cut.
- ❌ "Code should be readable" — unenforceable, useless.
- ❌ Allowing both exceptions and Result types — pick one for the domain layer.

## Handoff

When the file is written and the user confirms:

> Phase 4 complete. Next is `/brief-to-tasks` (produces `TASKS.md`) — decomposes the work into vertical slices, each citing the conventions and patterns it exercises.
