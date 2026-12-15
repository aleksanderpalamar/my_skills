---
name: iniciar-projeto
description: 'Prepara um repositório novo, ou um existente sem processo, com um fluxo de trabalho completo - AGENTS.md e CLAUDE.md, Note.md, e o quality gate da skill criar-quality-gate, com template de PR, proteção da main e release por tag. Use quando o usuário disser "vou começar um projeto novo", "crie o repo", "organize o fluxo de trabalho deste projeto" ou "prepare este projeto para trabalhar com Claude e Codex".'
---

# Iniciar projeto

Monte só o processo. A arquitetura e o código do produto ficam para depois: em projeto grande, `code-flow`; em tarefa definida, `implementar-tarefa`.

## 1. Descobrir

Olhe o diretório antes de perguntar. Num repositório existente, preserve o que há e mostre os conflitos; nunca sobrescreva `AGENTS.md`, `CLAUDE.md` ou workflows.

Confirme numa única mensagem só o que não der para deduzir:
- objetivo em uma frase e **o que o projeto não é** (sem isso, "seguir a lógica do projeto X" pode ser entendido como "rodar sobre o projeto X", e o começo se perde);
- linguagem e forma de distribuição;
- repositório público ou privado e licença;
- referências: usar como dependência, copiar o comportamento ou só o visual?

## 2. Criar os arquivos

Os modelos estão em `assets/`. Troque tudo que está entre `{{ }}` e apague o que não se aplica.

| Modelo | Destino |
|---|---|
| `AGENTS.md` | `AGENTS.md` |
| `Note.md` | `Note.md` |

- **`CLAUDE.md`**: uma linha, `@AGENTS.md`, para Claude e Codex lerem a mesma regra sem cópias divergentes.
- **Comandos do projeto**: é a seção mais importante do `AGENTS.md`, porque as outras skills do fluxo leem dali. Execute cada comando antes de escrever. Sem código ainda, deixe "a definir".
- **`Note.md`**: pergunte se entra no Git. Em repositório público, o padrão é deixar de fora, no `.gitignore`, junto com `dist/`.

## 3. Quality gate e release

Use a skill `criar-quality-gate`: ela gera o CI, o template de PR, a auditoria de segurança e a proteção da main, e explica a release por tag. Espere haver código com ao menos um teste, porque o gate precisa de algo para verificar. Até lá, registre como pendente no `Note.md`.

## 4. Publicar, com autorização

Mostre os arquivos e peça autorização antes de cada passo externo: criar o repositório no GitHub (confirme a visibilidade), enviar a main e aplicar a proteção.

A proteção da main segue a ordem da skill `criar-quality-gate`.

## 5. Conferir

- Nenhum `{{` sobrando: `grep -rn '{{[A-Z_]*}}' AGENTS.md Note.md`.
- Cada comando do `AGENTS.md` foi executado.

Termine com o que foi criado, o que ficou pendente e o fluxo: `implementar-tarefa` → `pacote-teste` → `resolver-apontamentos` / `destravar-ci` → `fechar-pr` → `lancar-release`, com `retomar-contexto` no começo de cada sessão.
