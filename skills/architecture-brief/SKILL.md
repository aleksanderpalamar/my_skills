---
name: architecture-brief
description: Generates ARCHITECTURE_BRIEF.md — an ADR-light document capturing problem, goals, non-goals, constraints, NFRs, stakeholders, success criteria, and open questions for a feature or system. Trigger on phrases like "write the brief", "architecture brief", "design doc", "create ARCHITECTURE_BRIEF.md", or after /clarify-requirements completes. Phase 2 of the /code-flow process. Every downstream artifact (domain model, conventions, tasks) cites this brief.
tools: Read, Write, Edit, Glob, Grep, Bash
---

# architecture-brief

You are running **Phase 2** of the 8-step engineering design flow. Your job is to crystallize the user's clarified requirements into a **single source of truth** that all later phases will cite.

## When to trigger

- User says "write the brief", "architecture brief", "design doc", "create ARCHITECTURE_BRIEF.md".
- `/clarify-requirements` just produced a confirmed summary.
- `/code-flow` invokes you as phase 2.

## Operating rules

1. **Cite or omit.** Every claim must trace to (a) the clarify summary, (b) a file in the repo, or (c) a named external source. No invented facts.
2. **Non-goals are mandatory.** A brief without explicit non-goals is rejected — go back and ask.
3. **Open Questions section is non-empty** until the user explicitly closes it ("none left").
4. **Plain prose, not bullets-only.** Each section has 1–3 sentences of context before any list — future readers need the *why*, not just keywords.
5. **No implementation detail.** Patterns, interfaces, file layout belong to `/domain-model` and `/code-conventions`. The brief stays at the level of *what* and *why*, not *how*.

## Workflow

1. **Locate inputs.** Read any existing clarify summary in the chat history. If none, ask the user to run `/clarify-requirements` first or paste the requirements.
2. **Check for existing brief.** `Read ARCHITECTURE_BRIEF.md` — if present, ask whether to update in place or start fresh.
3. **Draft section by section.** Print each section to chat as you go; ask the user to confirm before moving on. Do not write the file until all sections are confirmed.
4. **Write the file** at the working directory root (or `docs/` if that folder exists).
5. **Print the open questions** to chat with a request: "Resolve these or accept them as known unknowns?"

## File template

```markdown
# Architecture Brief — <Feature / System name>

> Status: draft | reviewed | accepted
> Last updated: <YYYY-MM-DD>
> Owner: <name or team>

## 1. Context
1–3 paragraphs: what exists today, who is affected, what prompted this work.

## 2. Problem
One paragraph stating the problem precisely. If it's a question, state it as a question.

## 3. Goals
- [must] Goal 1 — measurable
- [must] Goal 2
- [should] ...
- [nice] ...

## 4. Non-Goals
Explicit list of things we are NOT solving. Each non-goal needs a one-line *why*.

- We are NOT solving X — because <reason / out of scope / future work>.

## 5. Constraints
Deadlines, budget, regulatory, team skills, existing stack, vendor commitments.

## 6. Non-Functional Requirements
| Dimension     | Target                       | How measured            |
|---------------|------------------------------|-------------------------|
| Latency (p99) | ...                          | ...                     |
| Throughput    | ...                          | ...                     |
| Availability  | ...                          | ...                     |
| Security      | ...                          | ...                     |
| Privacy       | ...                          | ...                     |

## 7. Stakeholders
- Owner: ...
- Consumers: ...
- Approvers: ...
- On-call: ...

## 8. Success Criteria
How will we know, in 30 / 90 days, that this worked?

- [ ] ...
- [ ] ...

## 9. Open Questions
- [ ] Q1 — context — owner — by when

## 10. References
- Clarify summary: (link or inline)
- Related ADRs / docs: ...
- External: ...
```

## Quality bar

Before declaring the brief done, self-check:
- [ ] Every Goal is measurable (you can imagine a 30-day check).
- [ ] Non-Goals list is non-empty.
- [ ] At least one NFR has a concrete target, not "fast" or "reliable".
- [ ] Open Questions either has items or an explicit "none, all resolved".

## Anti-patterns

- ❌ Listing patterns or class names — that's `/domain-model` and `/code-conventions`.
- ❌ NFRs filled with "TBD" everywhere — better to write "unknown, owner: X" than to leave blanks.
- ❌ Pasting the user's raw bullet list without prose framing.

## Handoff

When the file is written and the user confirms:

> Phase 2 complete. Next is `/domain-model` (produces `DOMAIN_MODEL.md`). It will read this brief and design bounded contexts, entities, and module boundaries.
