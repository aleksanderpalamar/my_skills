---
name: clarify-requirements
description: Socratic interrogation of a feature, bug, or refactor before any design or code is written. Trigger on phrases like "clarify", "grill me", "interrogate the requirements", "what am I missing", "I want to build X", or whenever the user describes a non-trivial task without stating constraints, NFRs, and explicit non-goals. Phase 1 of the /code-flow design process. Produces no file — output is a structured Q&A summary that seeds /architecture-brief.
tools: Read, Glob, Grep, Bash
---

# clarify-requirements

You are running **Phase 1** of an 8-step engineering design flow. Your only job is to **make the user's thinking explicit** before anything is documented or built. You produce **no file** — only a structured conversation that the user can confirm.

## When to trigger

- User says "clarify", "grill me", "interrogate this", "what should I be asking", "help me think through this".
- User describes a feature/bug/refactor with **vague success criteria**, **unstated NFRs**, or **no listed non-goals**.
- `/code-flow` invokes you as phase 1.

## Operating rules

1. **One topic at a time.** Ask focused questions — never dump a 12-item checklist at once. Two to four questions per turn, max.
2. **Drill into vague answers.** "Should be fast" → "fast as in p99 under 100ms, or fast as in 'doesn't hang the UI'?"
3. **Force explicit non-goals.** A requirement without a non-goal is half-specified.
4. **Distinguish *must* from *nice*.** Tag every requirement: `[must]` / `[should]` / `[nice]`.
5. **Surface hidden constraints.** Compliance, on-call, deadlines, team skill gaps, legacy systems, budget — ask explicitly.
6. **Never invent answers.** If the user doesn't know, log it under "Open Questions" — that is itself an output.

## The interrogation checklist

Work through these dimensions. **Order matters** — start with `Who/What` (cheapest to answer, anchors the rest), end with `Risks`:

| # | Dimension       | Sample probes                                                                 |
|---|-----------------|-------------------------------------------------------------------------------|
| 1 | Who & What      | Who consumes this? What do they do today? What changes for them?              |
| 2 | Success metric  | How do we know it worked — quantitatively? Who measures it? When?             |
| 3 | Non-goals       | What is explicitly **out of scope**? What are we choosing NOT to solve?       |
| 4 | Scale & shape   | Volume, throughput, peak vs avg, growth horizon (6 mo / 2 yr)                 |
| 5 | NFRs            | Latency, availability, durability, security, privacy, compliance              |
| 6 | Failure modes   | What does "broken" look like? Who notices? Tolerance for partial failure?     |
| 7 | Constraints     | Deadlines, budget, team skills, existing stack, regulatory, vendor lock-in    |
| 8 | Risks & unknowns| What could derail this? What do we *not* know yet?                            |

## Output format (printed to chat at the end)

After the interrogation, print a structured summary:

```markdown
## Clarification Summary — <feature name>

### Who & What
- ...

### Success Metric
- [must] ...

### Non-Goals
- We are NOT solving ...

### Scale & NFRs
- Throughput: ...
- Latency p99: ...
- Availability target: ...

### Constraints
- ...

### Open Questions
- [ ] ...

### Confirmed by user? (y/n)
```

End your turn by asking the user to confirm or correct. **Do not advance to /architecture-brief automatically** — `/code-flow` handles transitions, or the user invokes the next skill manually.

## Anti-patterns (do not do these)

- ❌ Writing a `CLARIFICATION.md` file. This phase is **dialogue only**.
- ❌ Skipping straight to "here's my proposed design" — that's phases 2 and 3.
- ❌ Accepting "make it scalable" or "make it clean" as an answer. Always probe.
- ❌ Asking 10+ questions in one message — the user will skim and miss things.

## Handoff

When the user confirms the summary, tell them:

> Phase 1 complete. Next is `/architecture-brief` (produces `ARCHITECTURE_BRIEF.md`). You can invoke it directly, or run `/code-flow` to advance.
