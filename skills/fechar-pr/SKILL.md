---
name: fechar-pr
description: 'Faz o merge de um ou mais PRs com segurança, apaga as branches no remoto e no local, remove a worktree e atualiza a main. Use quando o usuário pedir explicitamente o merge - "pode fazer o merge, excluir a branch remoto e local e o pull na main", "faz o merge do PR #N", "pode mergear". Não use por conta própria depois de terminar uma correção, de o CI passar ou de uma pergunta sobre merge.'
---

# Fechar PR

O merge é decisão do usuário. Só siga se ele pediu o merge deste PR. "Os testes passaram", "ficou ótimo" e "qual a ordem do merge?" não são pedidos.

## Por que usar o script

Num PR real, o merge falhou, mas o comando seguinte apagou a branch, e o GitHub fechou o PR sem merge. O script só limpa depois de ler `MERGED` do GitHub, e recusa a operação se houver commit local sem push.

## Passos

1. **Conferir**, sem alterar nada, de dentro do repositório:

   ```bash
   bash <pasta-desta-skill>/scripts/fechar-pr.sh <PR> --conferir
   ```

2. Se algo impedir, pare e diga o motivo:
   - CI rodando: acompanhe em segundo plano e siga quando passar, porque o pedido de merge continua valendo;
   - CI falhou: use `destravar-ci`;
   - conversas abertas: use `resolver-apontamentos` se o usuário pedir;
   - branch atrás da base ou com conflito: mescle a base na branch, valide, dê push e espere o CI;
   - falta revisão ou label humano: peça ao usuário. Nunca aplique o label, aprove nem use `--admin`, porque a conta do `gh` é a dele e a revisão perderia o sentido.

3. **Executar.** Acrescente `--metodo squash` ou `--metodo rebase` só se o projeto usar; o padrão é `merge`.

   ```bash
   bash <pasta-desta-skill>/scripts/fechar-pr.sh <PR>
   ```

   Pode rodar de novo se parar no meio: num PR já mesclado, ele faz só a limpeza que falta.

4. **Vários PRs:** um por vez, na ordem de dependência. Depois de cada um, confira o próximo de novo, pois a base mudou. Se um PR usa a branch de outro como base, o script mantém essa branch no remoto; mude a base do PR dependente antes de apagá-la.

5. **Issues:** o script mostra as issues ligadas ao PR. O GitHub só fecha com palavra em inglês (`Closes #N`). Se a issue que o PR resolve por inteiro continuar aberta, feche e avise. Se resolve só em parte, deixe aberta.

6. Registre no `Note.md`, se o projeto tiver um.

## Relatório

Commit na main, branches e worktrees removidas, issues fechadas e o que sobrou. Não gere pacote nem release, a menos que o mesmo pedido inclua isso.
