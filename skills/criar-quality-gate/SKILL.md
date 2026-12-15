---
name: criar-quality-gate
description: 'Cria em qualquer projeto um quality gate de GitHub Actions - check final único, regras do repositório testadas em Python, build, testes e lint da linguagem, gitleaks, análise de dependências, CodeQL ou Semgrep, auditoria de segurança com revisão humana por label, template de PR e proteção da main. Use quando o usuário pedir "crie os quality gates deste projeto", "quero um CI aqui", "configure o CI/CD", "adicione o security gate", "proteja a main" ou "monte o GitHub Actions", mesmo sem usar o termo quality gate. Não é para investigar um gate que já existe e falhou.'
---

# Criar quality gate

Gera o gate a partir de um plano que você revisa, em vez de escrever YAML à mão. O código do gate já está pronto em `assets/ci`.

`SKILL` abaixo é a pasta desta skill. Requer Python 3.11+, Git e `gh`.

## O padrão

- **Um check obrigatório**, "Quality Gate", que exige `success` de todos os jobs. Assim, criar um job não exige mexer na proteção da main.
- **O gate tem testes.** As regras ficam em `ci/`, em Python, e não soltas no YAML.
- **Só o que mudou é cobrado** em formatação e tamanho, para funcionar em projeto antigo sem reformar tudo.
- **O PR não audita a si mesmo.** A auditoria roda com o código da base e lê o PR só como dados.
- **Tudo fixado**: actions por SHA, ferramentas por versão e SHA-256, token somente leitura.
- **Mudança sensível pede uma pessoa**, que aplica o label `security-reviewed` depois do último push. O agente nunca aplica esse label: ele usa a conta do usuário, e o GitHub não saberia a diferença.

## 1. Entender o projeto

Leia `AGENTS.md`/`CLAUDE.md`, os manifestos, o README e os workflows existentes. Confira `git status` e a visibilidade:

```bash
gh repo view --json visibility,defaultBranchRef
```

Se já existir CI, entenda o que ele cobre. O gate novo deve absorver essas verificações, não duplicar nem apagar em silêncio.

## 2. Montar o plano

```bash
python3 SKILL/scripts/gerar.py versoes
python3 SKILL/scripts/gerar.py detectar . > <pasta-temporária>/gate-plano.toml
```

`versoes` confirma que os SHAs das actions ainda correspondem às tags. A detecção cobre Rust, Node, Python e Go, na raiz e um nível abaixo. Para outra linguagem, escreva um `[[jobs]]` com `linguagem = "outra"` e os passos, incluindo a instalação da ferramenta.

O plano é um rascunho. Revise:

- **Passos:** rode cada comando localmente antes de aceitá-lo, com limite de CPU (`systemd-run --user --scope -q -p MemoryMax=4G nice -n 10 ...`, 2 jobs). Um gate que nasce vermelho não serve. Se algo já falha hoje, mostre ao usuário e combine: corrigir antes ou deixar a verificação fora por enquanto. Não esconda a falha.
- **Testes:** todo job precisa de um passo `Testar`. Sem testes no projeto, diga isso e combine um primeiro teste; não crie um passo que sempre passa.
- **`pacotes_apt`:** bibliotecas do sistema que a compilação exige no Ubuntu 24.04.
- **Matriz:** debug e release em Rust dobra o tempo. Mantenha só se o projeto distribui binários.
- **Testes com tela ou D-Bus:** isole o ambiente, para não mexerem na sessão de quem roda localmente.
- **`terceiros`:** pastas com código copiado de fora.
- **`caminhos_sensiveis`:** pastas extras que pedem revisão, como `packaging` ou `migrations`. Workflows, `ci/`, manifestos, lockfiles e Dockerfile já estão incluídos.
- **`revisao`:** grupos que pedem o label. Cada um tem custo: num site ou API, `rede` e `dados` disparam em quase todo PR, e o usuário acaba aprovando sem ler. Proponha só os que fazem sentido. Os bloqueios (chave privada, `curl | sh`, TLS desligado, action sem SHA) ficam sempre ativos.
- **`codeql` ou `semgrep`:** o `detectar` consulta o repositório no GitHub e escolhe. Público com licença open source usa CodeQL; privado, sem licença ou ainda fora do GitHub usa Semgrep. Se o repositório vai ser criado depois, ajuste pela visibilidade que ele terá. Deixe um dos dois ativo.
- **`auditoria`:** leia `references/implantacao.md` antes de desligar.

Mostre ao usuário um resumo curto: jobs, o que bloqueia, o que pede o label dele e o que ficou de fora. Siga quando ele concordar, ou direto se ele já mandou implementar.

## 3. Gerar

Numa branch própria, como `ci/quality-gate`:

```bash
python3 SKILL/scripts/gerar.py montar . <pasta-temporária>/gate-plano.toml
```

Se algum arquivo já existir com outro conteúdo, nada é gravado e os conflitos são listados. Mescle à mão e rode com `--conflitos manter`. Use `substituir` só com autorização. Se mantiver um template de PR antigo, acrescente as linhas do checklist, senão todo PR falha.

Depois, ajuste ao projeto:
- `deny.toml`: libere em `allow-git` só as origens Git usadas.
- `ci/SECURITY-GATE.md` e o checklist: retire o que foi desligado no plano. O documento não pode prometer proteção que não existe.
- `AGENTS.md`: acrescente "siga o `ci/SECURITY-GATE.md`; não enfraqueça o gate nem aplique o label `security-reviewed`". Se o arquivo não existir, proponha criar.

## 4. Verificar localmente

```bash
export RUNNER_TEMP=<pasta-temporária> PYTHONDONTWRITEBYTECODE=1
python3 -m unittest discover -s ci/tests
python3 -m ci.check --base origin/main --worktree
bash ci/actionlint.sh
bash ci/gitleaks.sh
bash ci/osv-scanner.sh      # ou: bash ci/cargo-deny.sh .
bash ci/semgrep.sh "$RUNNER_TEMP/semgrep" <grupos do plano>   # se o plano usa Semgrep
python3 -m ci.security sarif "$RUNNER_TEMP/semgrep"
```

- **Credencial no histórico:** pare e avise. Ela precisa ser revogada; apagar a linha não resolve. Não mostre o valor e não crie exceção sem o usuário confirmar que é falso positivo.
- **Alerta do Semgrep:** `[bloqueado]` reprova e `[aviso]` só informa. Confira no código se procede e corrija. Para falso positivo, use `# nosemgrep: <regra>` na primeira linha apontada, nunca `nosemgrep` sem a regra; a auditoria pede o label para isso.
- **Dependência vulnerável:** mostre a lista e combine a atualização. Uma exceção leva motivo e data de validade.

Prove que o gate reprova: num commit descartável fora da branch, remova `security` de `needs` ou inclua um arquivo acima do limite e veja falhar.

## 5. Implantar

Siga `references/implantacao.md`, que tem a ordem certa e os bloqueios do GitHub que já custaram tempo. Push, PR, merge e proteção da main são autorizações separadas.

## Release

Só se o usuário pedir CD ou publicar versões: leia `references/release.md`.

## Relatório

O que o gate verifica, o que bloqueia, o que depende do usuário (com os passos), o que foi testado de verdade e o que só o primeiro run no GitHub vai confirmar.
