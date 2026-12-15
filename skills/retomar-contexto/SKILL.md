---
name: retomar-contexto
description: 'Recupera o estado real de um projeto no começo de uma sessão ou passa o trabalho de um agente para outro (Claude Code e Codex), usando Note.md, memórias e o Git. Use quando o usuário disser "leia o Note.md e a memória do codex", "se atualize no contexto", "continue de onde o codex parou", "continue de onde você parou", "registre no Note.md para o codex", "meu limite está acabando" ou perguntar em que pé está o projeto.'
---

# Retomar contexto

Claude e Codex se revezam no mesmo projeto. As notas dizem a intenção; o Git e o GitHub dizem a verdade. Quando discordarem, vale o Git, e a divergência merece aviso.

## Retomar

1. Leia o `AGENTS.md`/`CLAUDE.md` inteiro.
2. Leia o fim do `Note.md` (`tail -n 60`), ou a linha indicada (`Note.md:483`). O arquivo pode ser enorme: busque por assunto em vez de ler tudo.
3. Leia a memória do outro agente, só o que for deste projeto:
   - Codex: `~/.codex/memories/memory_summary.md`, depois os arquivos de `rollout_summaries/` ligados ao projeto. Se o usuário der um ID de sessão, procure em `~/.codex/sessions/`.
   - Claude: `~/.claude/projects/<caminho-do-projeto-com-hífens>/memory/MEMORY.md` e os arquivos apontados. Confira também a pasta de memória do diretório em que as sessões foram abertas.
4. Confira o estado real, sem alterar nada:

   ```bash
   git fetch origin
   git status -sb
   git worktree list
   git branch -vv
   git log --oneline -15 origin/main
   gh pr list
   ```

   Procure mudança sem commit, commit sem push, PR com CI falho ou conversa aberta.
5. Se havia trabalho pela metade, leia o diff e rode os testes dele antes de confiar que estava pronto.

Responda em poucas linhas: o que já está na main, o que está em andamento e onde parou, o que está pendente e qual o próximo passo.

Se o usuário pediu só para se atualizar, pare aí. Se pediu para continuar, continue exatamente da tarefa interrompida. As autorizações anteriores (push, PR, merge) não passam de uma sessão para outra, a menos que ele repita.

## Registrar

Anexe ao fim do `Note.md`, com a data e no mesmo turno do evento: PR aberto, mesclado ou fechado; pacote gerado ou validado; issue resolvida; release; decisão técnica e o porquê.

```markdown
- 2026-12-14: PR #157 (perf/validacao-fatiada) mesclado na main (31c7bc6); issue #62 fechada; falta validar instalado.
```

O `Note.md` é técnico: tarefas concluídas, em andamento ou pendentes. Não entram recados, humor, pausas nem combinados de conversa. Nunca grave senhas ou tokens.

Numa passagem para outro agente, acrescente: branch e worktree atuais, o que está sem commit, último comando que passou ou falhou, próximo passo concreto, o que **não** está autorizado e o caminho da sua memória.
