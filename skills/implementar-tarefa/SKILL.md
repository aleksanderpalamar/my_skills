---
name: implementar-tarefa
description: 'Conduz uma tarefa ou issue do pedido até a branch pronta - investiga, apresenta um plano curto, espera a autorização, implementa com TDD em branch própria e para antes do que não foi autorizado. Também agrupa várias issues em PRs. Use quando o usuário passar uma issue do GitHub, disser "a próxima tarefa é", "analise esta issue", "quais issues podem entrar no mesmo PR", relatar um bug para corrigir ou pedir uma feature num projeto existente, mesmo sem citar plano ou branch.'
---

# Implementar tarefa

O usuário decide o escopo e o visual; você decide os detalhes técnicos. Os maiores desperdícios vieram de acrescentar o que não foi pedido e de começar antes de entender o problema.

## 1. Entender

- Leia o `AGENTS.md`, o pedido inteiro, a issue com comentários e as imagens.
- Investigue o código e, se for bug, reproduza. Separe o que você comprovou do que é hipótese.
- Se houver projeto de referência, aprenda o comportamento e adapte à identidade do projeto atual. Não leve nomes do outro projeto para o código e confira a licença antes de reaproveitar trechos.
- Uma ambiguidade que muda o resultado merece **uma** pergunta objetiva. No resto, escolha e informe.

## 2. Planejar e parar

Se o pedido é "analise", "planeje" ou só o link da issue, apresente o plano e espere "pode implementar". Se ele já manda implementar e o escopo está claro, siga direto.

O plano tem: causa ou objetivo, o que muda para quem usa, entregas ligadas a frases do pedido, testes, nome da branch e o que fica fora. Uma entrega sem frase correspondente vira pergunta, não código.

Se a issue define uma ordem de implementação, siga exatamente essa ordem, uma etapa por vez, sem adiantar itens.

**Várias issues:** agrupe as que mexem nos mesmos arquivos ou dependem uma da outra, diga a ordem e o motivo, e confira se alguma já foi resolvida na main. Só junte num PR quando o usuário concordar.

## 3. Implementar

1. Crie a branch a partir da main remota atualizada (`feat/`, `fix/`, `refactor/`, `perf/`, `docs/`, `ci/`), de preferência numa worktree se houver outro trabalho em andamento. Só as branches combinadas. Se o ajuste é de um PR aberto, ele vai **nesse** PR.
2. Escreva o teste que falha, implemente o mínimo e refatore. Siga as regras do `AGENTS.md`.
3. No visual, faça só o pedido. Transparência, sombra, escurecimento ou cantos arredondados que ninguém pediu precisam de pergunta, mesmo que estejam na referência. Para desenho novo, mostre uma prévia antes.
4. Se mudar nome, caminho ou formato salvo, migre os dados do usuário. Atualizar não pode apagar configuração nem histórico.
5. Problema fora do escopo vai para o relatório, sem correção.

## 4. Verificar

Rode os comandos da seção "Comandos do projeto" do `AGENTS.md`, com os limites de CPU indicados; se não houver, use os do CI. Para interface, execute o programa, olhe o resultado e confira **todos** os lugares afetados. Faça isso em ambiente isolado, sem mexer na sessão, nos dados ou nos processos do usuário. Nunca teste suspender, reiniciar ou desligar.

Mudou dependência? Compile tudo e audite antes do push.

## 5. Entregar só o autorizado

Commit, push, PR, pacote, merge e release são autorizações separadas. "Pode implementar e abrir o PR" inclui commit e push; "pode implementar" não. "Faça push sem abrir PR" significa exatamente isso.

No PR, use o template do projeto, descreva antes e depois, liste os comandos rodados e o que falta validar à mão. Para ligar issues, escreva `Closes #N`, em inglês, porque "Fecha #N" não fecha nada. Para resolução parcial, use `Refs #N`.

Registre no `Note.md`, se houver.

## Relatório

O que mudou para quem usa, como foi verificado, o que não foi verificado e o próximo passo que depende do usuário. Curto, sem tabelas de detalhes internos.
