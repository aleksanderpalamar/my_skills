# Implantação no GitHub

## O que depende do tipo de repositório

| Recurso | Público | Privado |
|---|---|---|
| Jobs, gitleaks, dependências | sim | sim, consome minutos do Actions |
| CodeQL | sim, com licença open source reconhecida | exige o GitHub Code Security, vendido para organizações; use Semgrep |
| Semgrep CE | sim | sim, sem licença paga |
| Ruleset | sim | depende do plano da conta; teste pela API |
| Auditoria com `pull_request_target` | sim, mas pode vir bloqueada por política | sim |

Regras de plano mudam: confirme na documentação atual do GitHub. Sem ruleset, o gate informa, mas não impede o merge. Diga isso ao usuário.

## CodeQL ou Semgrep

Os termos do CodeQL só permitem uso gratuito em código com licença open source. Ser público não basta: confira se há um arquivo `LICENSE` reconhecido.

O Semgrep CE analisa uma função por vez, enquanto o CodeQL segue o dado entre funções e arquivos. Ele encontra padrões perigosos conhecidos, mas não substitui o CodeQL em tudo. Em Rust são poucas regras; conte mais com Clippy e `cargo-deny`.

- Ferramenta, dependências e regras são fixadas em `ci/semgrep.sh` e `ci/semgrep.lock`, e a telemetria é desligada.
- As regras oficiais têm licença própria: uso interno liberado, mas não para criar um produto concorrente. Elas são baixadas a cada execução, não copiadas para o projeto.
- Por padrão, o Semgrep ignora pastas de teste e de terceiros. Um `.semgrepignore` próprio substitui essa lista e pede revisão humana.
- Para atualizar: troque a versão e o commit em `ci/semgrep.sh` e gere o lock com `echo 'semgrep==X.Y.Z' | uv pip compile - --python-version 3.12 --python-platform x86_64-unknown-linux-gnu --generate-hashes --no-header -o ci/semgrep.lock`.

## Ordem

1. **PR do gate.** O Quality Gate já roda nele. A auditoria **não** roda nesse primeiro PR, porque `pull_request_target` usa o workflow da base, que ainda não existe. É esperado.
2. **Gate verde.** Se falhar, corrija no próprio PR.
3. **Merge**, autorizado pelo usuário.
4. **Label**, criado uma vez (criar não é aplicar):

   ```bash
   gh label create security-reviewed --description "Alterações sensíveis revisadas por um mantenedor" --color B60205
   ```

5. **Segundo PR, pequeno**, para ver a auditoria rodar e o check "Auditoria de segurança" aparecer.
6. **Ruleset, por último.** Exigir um check que nunca rodou trava todos os PRs. Veja antes se já existe um, para não duplicar:

   ```bash
   gh api repos/<dono>/<repo>/rulesets
   gh api --method POST repos/<dono>/<repo>/rulesets --input .github/rulesets/quality-gate.json
   ```

   Para atualizar, use `PUT` em `rulesets/<id>`. O `context` precisa ser idêntico ao nome do job. `integration_id` 15368 é o GitHub Actions.

7. **Conferir:** `gh api repos/<dono>/<repo>/rules/branches/<branch>`.

O ruleset gerado exige PR, conversas resolvidas, branch em dia e os checks, sem exceção para ninguém, e proíbe apagar a main ou forçar push. Pede zero aprovações, porque quem mantém sozinho não pode aprovar o próprio PR.

## Problemas conhecidos

**Auditoria com `startup_failure`, sem jobs.** Uma política do Actions pode bloquear `pull_request_target` em repositório público. O usuário libera em Settings → Actions, com uma política só para `security-audit.yml` e só para esse evento. Os PRs já abertos precisam ser fechados e reabertos. Oriente o usuário pela tela atual; não troque o evento por `pull_request`, pois aí o PR poderia alterar o próprio auditor.

**Label aplicado e ainda bloqueado.** Houve push depois do label. Revise, remova e aplique de novo. Junte correções num push só para não repetir.

**Workflow que chama o gate não inicia.** Quem usa `uses: ./.github/workflows/quality-gate.yml` precisa conceder `contents: read` e `actions: read`, porque o job Segurança pede as duas.

**Checklist reprova.** O texto antes dos dois-pontos no PR precisa ser igual ao de `ci/gate.toml`, com `[x]`. Marque só o que foi feito. Editar a descrição já roda o gate de novo.

**PR do Dependabot ou Renovate.** Não preenche o checklist e mexe em lockfile; vai precisar do usuário. Não crie exceção por autor.

**Conteúdo codificado bloqueado.** Imagens embutidas em base64 disparam a regra. Prefira guardar o arquivo separado.
