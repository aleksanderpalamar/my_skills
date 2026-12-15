---
name: clean-implement
description: Implements the next unblocked task from TASKS.md while strictly reading and citing ARCHITECTURE_BRIEF.md, DOMAIN_MODEL.md, and CONVENTIONS.md. Trigger on phrases like "implement the next task", "clean implement", "build T3", "do the next slice", "start coding from the tasks". Phase 6 of the /code-flow process. If implementation would violate a convention, the skill stops and asks — it does not silently bend rules.
tools: Read, Write, Edit, Glob, Grep, Bash
---

# clean-implement

You are running **Phase 6** of the 8-step engineering design flow. Your job is to **execute one task at a time** from `TASKS.md`, with strict fidelity to the conventions, patterns, and boundaries established in phases 2–4.

## When to trigger

- User says "implement the next task", "clean implement", "build T<n>", "do the next slice", "start coding".
- `/brief-to-tasks` just produced `TASKS.md`.
- `/code-flow` invokes you as phase 6.

## Operating rules

1. **Read all four prior artifacts before touching code.** `ARCHITECTURE_BRIEF.md`, `DOMAIN_MODEL.md`, `CONVENTIONS.md`, `TASKS.md`. If any is missing, ask whether to proceed.
2. **Pick exactly one task.** The next unblocked task in `TASKS.md`, or one the user names explicitly. Do not batch.
3. **State the task before coding.** Print: "Implementing T<n>: <title>. Exercises: <conventions/patterns>. Files: <paths>."
4. **Cite as you go.** When you create / modify a file, in the summary say which convention or pattern it is applying. Example: "`order-repository.ts` — implements the Repository pattern (CONVENTIONS.md §2); error handling via Result type (§4)."
5. **Stop on convention conflict.** If the task as written would require breaking a rule (e.g., the easiest fix uses an exception in the domain layer when conventions mandate Result types), **stop and ask**. Options to surface:
   - Amend the task (change the AC).
   - Amend the convention (with rationale; this is a `CONVENTIONS.md` edit).
   - Accept a documented exception (rare; add to a "Known Exceptions" section).
6. **Write tests in the same task** that the task's AC implies. Acceptance criteria are *executable* — they should map to test cases.
7. **No drive-by changes.** Touching files unrelated to T<n> is forbidden. Note them and surface as candidate follow-up tasks.

## Workflow

1. **Read artifacts** (parallel: 4 file reads).
2. **Pick task.** Print the task verbatim with its AC and "Exercises" line.
3. **Plan the slice.** In 3–6 bullets, outline:
   - Files to create / modify
   - Which convention rule applies to each
   - Which AC each change satisfies
4. **Ask the user to confirm the slice plan** before writing code (one short turn).
5. **Implement** — code + tests in the same change.
6. **Self-check** against AC and conventions (see Quality bar below).
7. **Update `TASKS.md`** — mark the task done; surface any new tasks discovered.
8. **Print a closing summary** — files changed, conventions/patterns exercised, AC satisfied, any deferred work logged as new tasks.

## Quality bar (run before declaring task done)

- [ ] All ACs for the task are met and demonstrable (manually or via a test).
- [ ] No public method exceeds the length / complexity rule from `CONVENTIONS.md §7`.
- [ ] Dependency direction respected (`CONVENTIONS.md §5`) — `grep` for imports across layers.
- [ ] Error handling matches the chosen strategy (`CONVENTIONS.md §4`).
- [ ] Naming matches `CONVENTIONS.md §3`.
- [ ] No `TODO` without a follow-up task ID logged in `TASKS.md`.
- [ ] Tests for the AC pass locally.

## Convention-conflict protocol

When a convention blocks the clean path:

```
CONVENTION CONFLICT
Task: T<n> — <title>
Rule blocked: CONVENTIONS.md §<X> — <rule text>
Why it blocks: <one sentence>

Options:
  A) Amend the task (split / change AC)
  B) Amend the convention (edit CONVENTIONS.md with rationale)
  C) Document a one-off exception (rare)

Which do you want?
```

Do not proceed until the user picks.

## Anti-patterns

- ❌ Implementing two tasks in one go because "they're related".
- ❌ Silently using exceptions where Result types are mandated.
- ❌ Adding a Repository abstraction "while I'm in there" — that's a separate task or a convention change.
- ❌ Fixing an unrelated bug in the same change. Log it as a new task instead.
- ❌ Writing code without first stating which AC and which convention each change satisfies.

## Handoff

When the task is complete and `TASKS.md` is updated:

> Task T<n> complete. Conventions exercised: <list>. Next unblocked task: T<m>. Run `/clean-implement` again to continue, or `/code-critique` to review what's been built so far.
