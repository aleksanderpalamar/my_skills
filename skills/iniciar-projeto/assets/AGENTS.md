# AGENTS.md

Estas regras valem para toda mudança no projeto.

## O projeto

{{OBJETIVO}}

Não é: {{O_QUE_NAO_E}}

## Comandos do projeto

| Uso | Comando |
|---|---|
| Formatar | `{{FORMATAR}}` |
| Lint | `{{LINT}}` |
| Testar | `{{TESTAR}}` |
| Compilar | `{{COMPILAR}}` |
| Executar em ambiente isolado | `{{EXECUTAR}}` |
| Pacote local | `{{EMPACOTAR}}` |

Compilação e testes pesados usam no máximo 2 jobs, prioridade baixa e 4 GB de memória:
`systemd-run --user --scope -q -p MemoryMax=4G nice -n 10 <comando>`.

## Código

- Uma responsabilidade por módulo e função (SRP); regras de negócio dependem de abstrações (DIP).
- Arquivos com cerca de 200 linhas no máximo.
- Sem comentários no código, salvo autorização.
- Retorno antecipado em vez de condicionais aninhadas.
- Tipos e enums para representar estados. Erros esperados são tratados, não ignorados.
- Sem duplicação e sem abstração prematura.

## Testes

- TDD: primeiro o teste que falha.
- Toda correção inclui, quando possível, um teste que reproduz o problema.
- Nenhum aviso novo sem justificativa.

## Escopo

- Cada mudança em sua própria branch. Ajuste de um PR aberto vai no próprio PR.
- Faça o que foi pedido. Melhorias e problemas fora do escopo vão para o relatório.
- Efeito visual que não foi pedido precisa de pergunta antes.
- Mudança de nome, caminho ou formato migra os dados existentes do usuário.

## Autorização

Commit, push, PR, pacote, merge, tag e release são autorizações separadas. Pergunta não é ordem.

## Versão

SemVer 2.0.0: MAJOR quebra compatibilidade, MINOR acrescenta funcionalidade, PATCH corrige.

## Segurança

- Sem telemetria, coleta de dados, credenciais no código ou comunicação externa sem finalidade documentada.
- Não desligar, enfraquecer ou contornar verificações do Quality Gate.
- Label ou aprovação de revisão humana só é aplicado por uma pessoa.

## Continuidade

Registre no fim do `Note.md`, com data, PRs, merges, pacotes, validações e decisões técnicas. Nada de recados nem credenciais.
