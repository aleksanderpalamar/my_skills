---
name: resolver-apontamentos
description: 'Resolve os apontamentos de revisão de um PR (Codex, bot ou pessoa) do começo ao fim - lê as conversas abertas, confere se cada uma procede, corrige com teste, commita no próprio PR, responde e marca como resolvida. Use sempre que o usuário disser "analise os apontamentos do PR #N", "corrija os achados do codex", "resolva as conversas", colar links discussion_r ou pullrequestreview, ou disser que o merge está bloqueado por causa da revisão.'
---

# Resolver apontamentos

O pedido já autoriza corrigir, commitar no PR, dar push, responder e resolver as conversas. Não autoriza merge, pacote nem release.

## Passos

1. **Listar.** Rode o script desta pasta, de dentro do repositório. Ele traz todas as conversas abertas, mesmo que o usuário tenha colado só alguns links:

   ```bash
   bash <pasta-desta-skill>/scripts/apontamentos.sh listar <PR>
   ```

   Se o usuário citou vários PRs, liste todos. Se achar apontamento aberto em outro PR da mesma pilha, avise; não mexa nele sem pedido.

2. **Ir para a branch do PR.** Use a worktree dela, se existir (`git worktree list`). Confirme que o HEAD local é o mesmo do PR antes de editar.

3. **Conferir cada apontamento no código.** O revisor pode errar, e o código pode ter mudado depois do comentário. Classifique:
   - **procede**: descreva em uma frase como o problema acontece;
   - **já resolvido**: ache o commit que resolveu;
   - **não procede**: junte a evidência. Não mude código só para agradar o revisor.

   Comece pelos P1.

4. **Corrigir com teste.** Escreva primeiro o teste que falha por causa do problema e depois a correção. Procure o mesmo defeito em outros pontos tocados pelo PR, porque corrigir só a linha apontada costuma gerar nova rodada de revisão. O que estiver fora do escopo do PR vai para o relatório final, não para o código.

5. **Validar** com os comandos do projeto (seção "Comandos do projeto" do `AGENTS.md`; se não houver, os mesmos do CI).

6. **Commitar no próprio PR e dar push.** Nunca abra branch ou PR separado para isso. Junte as correções num push só: cada push refaz o CI e pode invalidar aprovações.

7. **Responder e resolver,** só depois do push, para o hash citado existir no PR. O texto vai pela entrada padrão, para crases e aspas não quebrarem o shell:

   ```bash
   bash <pasta-desta-skill>/scripts/apontamentos.sh responder <thread-id> <<'FIM'
   Corrigido em abc1234. A troca no meio do deslize agora parte da posição atual. Teste: `nova_troca_continua_de_onde_esta`.
   FIM
   ```

   Diga o commit, o que mudou e o teste. Se o apontamento não procede, responda com a evidência e deixe a conversa **aberta** para o usuário decidir, porque resolver esconde a divergência.

8. **Conferir** listando de novo. Atualize a descrição do PR se ela ficou errada e registre no `Note.md`, se o projeto tiver um.

## Relatório

Para cada apontamento: o problema em linguagem simples, se procedia e o que mudou. Depois, o estado do CI e o que depende do usuário (por exemplo, reaplicar um label de revisão). Pare aqui e espere o pedido de merge.
