---
name: lancar-release
description: 'Prepara e publica uma versão até ela aparecer de verdade no GitHub - confere o que entrou, valida o SemVer, abre o PR de versão, cria a tag, acompanha o workflow e escreve as notas. Use quando o usuário pedir explicitamente uma release - "gere a nova release 0.35.0", "pode lançar a versão", "vamos preparar a release", "cadê a release?", "arrume a descrição da release". Não use depois de um merge sem pedido, nem quando ele pedir pacote local para testar.'
---

# Lançar release

A release só está pronta quando está **publicada, com os arquivos e as notas**. PR aberto, tag enviada ou rascunho não contam. O usuário já cobrou várias vezes uma release que parou no meio.

## 1. Conferir o que entra

Atualize as referências (`git fetch --tags origin`) e olhe da última tag até `origin/main`, pelos commits e pelos PRs. Verifique também PRs abertos que o usuário possa achar que já entraram.

Valide o número:
- **PATCH**: só correções e melhorias internas;
- **MINOR**: funcionalidade nova compatível;
- **MAJOR**: quebra de compatibilidade.

Se o número pedido não bate com o conteúdo, diga em uma frase o que entrou e qual seria o número, e espere a resposta. Se bate, siga sem pedir confirmação.

## 2. PR de versão

Leia como o projeto publica (`RELEASE.md`, `.github/workflows/`) e siga o processo dele. No caso comum:

1. Branch `release/vX.Y.Z` a partir da main.
2. Mude a versão em **todos** os manifestos e no lockfile. Volte a revisão do pacote para 1.
3. Se só mudaram números de versão, não compile no PC do usuário: o CI faz isso, e um build local parece um pacote que ele não pediu.
4. Escreva as notas (modelo abaixo) num arquivo fora do Git, como `dist/releases/NOTAS-vX.Y.Z.md`.
5. Abra o PR, acompanhe o CI e avise quando estiver pronto.

**Pare e espere o merge ser autorizado,** salvo se o usuário já autorizou o fluxo completo.

## 3. Merge e tag

Faça o merge com a skill `fechar-pr`. Depois confirme que o HEAD da main é o commit do merge e tem a versão certa. Só então:

```bash
git tag -a vX.Y.Z <commit-do-merge> -m '<Projeto> X.Y.Z'
git push origin vX.Y.Z
```

Envie só essa tag. Nunca mova nem recrie uma tag publicada; erro em versão publicada vira uma nova PATCH.

## 4. Acompanhar até publicar

```bash
gh run list --workflow release.yml --limit 1
gh run watch <id> --interval 60 --exit-status
```

Rode em segundo plano. Se falhar, use `destravar-ci`. Falha comprovadamente intermitente: `gh run rerun <id> --failed`, na mesma tag.

Sem workflow de release, crie a release com `gh release create vX.Y.Z --verify-tag --notes-file <arquivo>` e anexe os arquivos que o projeto costuma publicar.

Se uma permissão bloquear o comando, diga na hora qual foi e o que o usuário precisa liberar. Não encerre como se tivesse publicado.

## 5. Notas e confirmação

```bash
gh release edit vX.Y.Z --notes-file dist/releases/NOTAS-vX.Y.Z.md
gh release view vX.Y.Z --json url,isDraft,publishedAt,assets
```

Confirme `isDraft` falso, os arquivos esperados e as notas no ar. Registre no `Note.md`, se houver, e avise com o link.

## Modelo das notas

Escreva para quem usa: o que muda na prática, não a lista de commits. Inclua tudo desde a última tag, sem citar bug que nasceu e foi corrigido entre versões, a menos que a pessoa tenha visto. Omita seções vazias.

```markdown
# Projeto vX.Y.Z

Resumo em duas ou três frases. Motivo do MAJOR, MINOR ou PATCH.

## Novidades
- **Nome da mudança (#12):** o que dá para fazer agora.

## Correções
- **Sintoma que a pessoa via (#13):** como ficou.

## Segurança

## Pacotes e atualização
Comando de instalação e o que reiniciar.
```
