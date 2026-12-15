# Quality Gate

O workflow `.github/workflows/quality-gate.yml` valida todos os PRs, os pushes na branch principal e,
por `workflow_call`, outros workflows, como o de release. O check final tem o nome estável
**Quality Gate** e exige `success` de todos os jobs: falha, cancelamento ou job pulado reprovam.

| Verificação | O que confere |
|---|---|
| Convenções | actionlint, testes do próprio gate, espaços no diff, tamanho dos arquivos, branch e checklist do PR |
| Jobs do projeto | Compilação, testes e lint; formatação só dos arquivos alterados |
| Segurança | Credenciais, dependências e, se ativada, análise estática. Ver [SECURITY-GATE.md](SECURITY-GATE.md) |

Arquivos antigos acima do limite de linhas podem ficar do mesmo tamanho ou diminuir, mas não crescer.
Arquitetura, adequação dos testes e impacto SemVer dependem de revisão humana: o checklist registra
essa avaliação, não a prova.

## Configuração

`ci/gate.toml` guarda branch, limite de linhas, extensões, pastas de terceiros, checklist, jobs
obrigatórios e grupos de revisão. Ao mudar o checklist, mude também o template do PR. Ao criar ou
remover um job, atualize `needs` do `quality-gate` e `jobs_obrigatorios`. Ao renomear um check
obrigatório, atualize o ruleset, ou os PRs ficarão esperando um check que não existe.

## Execução local

Requer Python 3.11 ou superior e Git. As ferramentas são baixadas em versão fixa e conferidas por SHA-256.

```bash
export RUNNER_TEMP=/tmp/quality-gate PYTHONDONTWRITEBYTECODE=1
python3 -m unittest discover -s ci/tests
python3 -m ci.check --base origin/main --worktree
python3 -m ci.format <job> --base origin/main --worktree
python3 -m ci.security audit --base origin/main
bash ci/actionlint.sh
bash ci/gitleaks.sh
```
