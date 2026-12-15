# my_skills

Skills para Claude Code e Codex.

## Instalar

```bash
curl -fsSL https://raw.githubusercontent.com/aleksanderpalamar/my_skills/main/instalar.sh | bash
```

Copia as skills para `~/.claude/skills` e `~/.agents/skills`. Requer `bash`, `curl` e `tar`.

Uma skill já instalada com conteúdo diferente é mantida. Para trocar pela versão do repositório, o que apaga a versão local:

```bash
curl -fsSL https://raw.githubusercontent.com/aleksanderpalamar/my_skills/main/instalar.sh | bash -s -- --substituir
```

Para ler o script antes de executar:

```bash
curl -fsSLO https://raw.githubusercontent.com/aleksanderpalamar/my_skills/main/instalar.sh
less instalar.sh
bash instalar.sh
```

Dentro de um clone do repositório, `./instalar.sh` usa os arquivos locais.

## Skills

| Skill | O que faz |
|---|---|
| `architecture-brief` | Generates ARCHITECTURE_BRIEF.md — an ADR-light document capturing problem, goals, non-goals, constraints, NFRs, stakeholders, success criteria, and open questions for a feature or system |
| `brief-to-tasks` | Decomposes ARCHITECTURE_BRIEF.md + DOMAIN_MODEL.md + CONVENTIONS.md into TASKS.md — an ordered list of vertical slices, each with files affected, acceptance criteria, dependencies, and the conventions/patterns it exercises |
| `clarify-requirements` | Socratic interrogation of a feature, bug, or refactor before any design or code is written |
| `clean-implement` | Implements the next unblocked task from TASKS.md while strictly reading and citing ARCHITECTURE_BRIEF.md, DOMAIN_MODEL.md, and CONVENTIONS.md |
| `code-conventions` | Generates CONVENTIONS.md — the "design tokens" of the codebase |
| `code-critique` | Reviews implemented code against CONVENTIONS.md, SOLID principles, and named code smells |
| `code-flow` | Orchestrates the 8-step engineering design flow (clarify-requirements → architecture-brief → domain-model → code-conventions → brief-to-tasks → clean-implement → code-critique) |
| `criar-quality-gate` | Cria em qualquer projeto um quality gate de GitHub Actions - check final único, regras do repositório testadas em Python, build, testes e lint da linguagem, gitleaks, análise de dependências, CodeQL ou Semgrep, auditoria de segurança com revisão humana por label, template de PR e proteção da main |
| `destravar-ci` | Investiga e resolve CI, quality gate ou GitHub Actions que falhou ou travou num PR ou release - lê o log, separa erro real, teste intermitente, dependência, regra do projeto e fila presa, e corrige no próprio PR. Use quando o usuário disser "o quality gate falhou", "deu erro no CI", "resolva este problema" com link de actions/runs, "por que o PR está falhando", "o CI está travado" ou "continua na fila". |
| `domain-model` | Generates DOMAIN_MODEL.md — bounded contexts, entities, value objects, aggregates, module boundaries, and public contracts (in pseudo-code), with Mermaid diagrams for high-level data/control flow |
| `fechar-pr` | Faz o merge de um ou mais PRs com segurança, apaga as branches no remoto e no local, remove a worktree e atualiza a main |
| `implementar-tarefa` | Conduz uma tarefa ou issue do pedido até a branch pronta - investiga, apresenta um plano curto, espera a autorização, implementa com TDD em branch própria e para antes do que não foi autorizado |
| `iniciar-projeto` | Prepara um repositório novo, ou um existente sem processo, com um fluxo de trabalho completo - AGENTS.md e CLAUDE.md, Note.md, e o quality gate da skill criar-quality-gate, com template de PR, proteção da main e release por tag |
| `lancar-release` | Prepara e publica uma versão até ela aparecer de verdade no GitHub - confere o que entrou, valida o SemVer, abre o PR de versão, cria a tag, acompanha o workflow e escreve as notas |
| `pacote-teste` | Gera um pacote local numerado para o usuário instalar e testar antes do merge ou da release, combinando branches quando preciso, com CPU e memória limitadas, checksums, roteiro de teste, comando de instalação e limpeza no final |
| `resolver-apontamentos` | Resolve os apontamentos de revisão de um PR (Codex, bot ou pessoa) do começo ao fim - lê as conversas abertas, confere se cada uma procede, corrige com teste, commita no próprio PR, responde e marca como resolvida |
| `retomar-contexto` | Recupera o estado real de um projeto no começo de uma sessão ou passa o trabalho de um agente para outro (Claude Code e Codex), usando Note.md, memórias e o Git |

## Licença

[MIT](LICENSE)
