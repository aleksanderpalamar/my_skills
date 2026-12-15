---
name: destravar-ci
description: 'Investiga e resolve CI, quality gate ou GitHub Actions que falhou ou travou num PR ou release - lê o log, separa erro real, teste intermitente, dependência, regra do projeto e fila presa, e corrige no próprio PR. Use quando o usuário disser "o quality gate falhou", "deu erro no CI", "resolva este problema" com link de actions/runs, "por que o PR está falhando", "o CI está travado" ou "continua na fila".'
---

# Destravar CI

"Resolva" significa deixar o CI verde, não só explicar o erro. A correção entra **no próprio PR**: abrir outro PR para isso já irritou o usuário com razão. Trabalhe só no PR citado.

## 1. Ler o erro real

```bash
gh pr checks <PR>
gh run view <id> --json status,conclusion,headSha,jobs
gh run view <id> --log-failed
```

Confirme que a execução é do último commit do PR. Veja **todos** os jobs que falharam antes de corrigir, para resolver num push só.

## 2. Classificar

| Situação | Como reconhecer | O que fazer |
|---|---|---|
| Erro do PR | Falha sempre, ligada ao diff | Reproduza, corrija com teste |
| Teste intermitente | O mesmo commit passa e falha | Veja abaixo |
| Dependência retirada ou vulnerável | Auditoria falha sem mudança no código | Atualize o mínimo, compile o workspace inteiro e audite no local antes do push |
| Regra do projeto | Formatação, tamanho de arquivo, checklist do PR | Ajuste o código ou a descrição; só marque o que foi feito |
| Revisão humana | Falta label ou aprovação | Explique o que revisar e peça ao usuário |
| Workflow não inicia | `startup_failure`, sem jobs | Confira sintaxe, permissões do workflow chamado e a política do Actions no repositório |
| Fila presa | `queued` sem jobs por muito tempo | Veja abaixo |

**Intermitente:** só use esse nome com evidência, como histórico ou repetição local. Reexecute com `gh run rerun <id> --failed` e informe a causa provável. Se o teste veio deste PR, conserte-o; se é antigo, pergunte se deve corrigir em outra branch.

**Fila presa:** confira <https://www.githubstatus.com>. Com incidente ativo, espere e avise. Sem incidente e com a execução órfã, cancelar e reexecutar costumam falhar. A saída que funcionou foi fechar o PR e abrir outro da mesma branch, com a mesma descrição e um comentário ligando os dois. Como isso muda o número do PR, confirme antes com o usuário. Não apague a branch.

## 3. Corrigir e confirmar

1. Reproduza com o mesmo comando do CI. Se não der, diga isso.
2. Corrija a causa. Não desligue teste, regra ou job de segurança, não use `continue-on-error` nem aumente limites só para passar.
3. Commite no PR e dê push. Se o pedido foi só "verifique", mostre a causa e a correção proposta antes.
4. Acompanhe em segundo plano até terminar. Se falhar por outro motivo, continue.
5. Avise se o push invalidou alguma aprovação que o usuário precisa refazer.

Não prometa que os próximos PRs não vão falhar; diga qual causa foi eliminada.

## Relatório

Causa em uma frase, o que foi corrigido, estado atual de cada verificação e o que depende do usuário.
