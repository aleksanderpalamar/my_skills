# my_skills

Skills for Claude Code and Codex: planning, implementation, code review, CI quality gates and releases.

## Install

```bash
curl -fsSL https://raw.githubusercontent.com/aleksanderpalamar/my_skills/main/instalar.sh | bash
```

This copies the skills to `~/.claude/skills` and `~/.agents/skills`. It requires `bash`, `curl` and `tar`.

If a skill is already installed with different content, your version is kept. To replace it with the one from this repository, which deletes your local version:

```bash
curl -fsSL https://raw.githubusercontent.com/aleksanderpalamar/my_skills/main/instalar.sh | bash -s -- --substituir
```

To read the script before running it:

```bash
curl -fsSLO https://raw.githubusercontent.com/aleksanderpalamar/my_skills/main/instalar.sh
less instalar.sh
bash instalar.sh
```

Inside a clone of this repository, `./instalar.sh` uses the local files.

## Skills

### Development workflow

These skills and the installer messages are written in Brazilian Portuguese.

| Skill | What it does |
|---|---|
| `iniciar-projeto` | Sets up a repository with `AGENTS.md`, `CLAUDE.md`, `Note.md` and a quality gate |
| `retomar-contexto` | Recovers the real state of a project at the start of a session, or hands work over between Claude Code and Codex |
| `implementar-tarefa` | Takes a task or issue from request to a finished branch: investigation, short plan, approval and TDD |
| `pacote-teste` | Builds a numbered local package to install and test before a merge or release |
| `resolver-apontamentos` | Works through PR review comments: checks each one, fixes it with a test, replies and resolves the thread |
| `criar-quality-gate` | Creates a GitHub Actions quality gate with build, tests, lint, secret scanning, dependency and static analysis, and human review of sensitive changes |
| `destravar-ci` | Investigates and fixes a failed or stuck CI run on a PR or release |
| `fechar-pr` | Merges PRs safely, then cleans up branches and worktrees and updates main |
| `lancar-release` | Prepares and publishes a release, from the SemVer check to the release notes |

### Engineering design flow

| Skill | What it does |
|---|---|
| `code-flow` | Orchestrates the whole flow, from requirements to implementation |
| `clarify-requirements` | Questions a feature, bug or refactor before any design or code is written |
| `architecture-brief` | Generates `ARCHITECTURE_BRIEF.md` with goals, constraints and open questions |
| `domain-model` | Generates `DOMAIN_MODEL.md` with bounded contexts, entities and module boundaries |
| `code-conventions` | Generates `CONVENTIONS.md` with patterns, naming, error handling and testing rules |
| `brief-to-tasks` | Breaks the design documents down into `TASKS.md`, an ordered list of vertical slices |
| `clean-implement` | Implements the next unblocked task from `TASKS.md`, following the design documents |
| `code-critique` | Reviews code against `CONVENTIONS.md`, SOLID principles and known code smells |

## License

[MIT](LICENSE)
