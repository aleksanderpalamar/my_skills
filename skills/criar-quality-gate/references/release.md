# Release por tag

O padrão: enviar a tag `vX.Y.Z` publica a versão, e nada é publicado sem passar de novo pelo gate. O empacotamento é específico de cada projeto.

Jobs, em ordem:

1. **version**: a tag segue SemVer sem sufixo, coincide com a versão de todos os manifestos e o commit está na main.
2. **quality**: o mesmo gate, por `workflow_call`.
3. **build**: pacotes, guardados como artefatos.
4. **assets**: confere a lista exata de arquivos e os metadados; gera `SHA256SUMS`.
5. **publish**: único com `contents: write`. Cria rascunho, envia, confere e só então publica. Recusa substituir uma release publicada.

Esqueleto. Troque `@SHA` pelos valores de `assets/versoes.toml`, busque os das outras actions com `gh api repos/<dono>/<repo>/commits/<tag> --jq .sha` e preencha o build:

```yaml
name: Release

on:
  push:
    tags: ['v[0-9]*.[0-9]*.[0-9]*']

permissions:
  contents: read

concurrency:
  group: release-${{ github.ref }}
  cancel-in-progress: false

jobs:
  version:
    name: Validar tag e origem
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@SHA
        with:
          fetch-depth: 0
          persist-credentials: false
      - run: python3 -m ci.release
        env:
          RELEASE_TAG: ${{ github.ref_name }}

  quality:
    needs: version
    permissions:
      contents: read
      actions: read
    uses: ./.github/workflows/quality-gate.yml

  build:
    needs: quality
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@SHA
        with:
          persist-credentials: false
      - run: DEFINIR
      - uses: actions/upload-artifact@SHA
        with:
          name: pacotes
          path: DEFINIR
          if-no-files-found: error

  publish:
    needs: build
    runs-on: ubuntu-24.04
    permissions:
      contents: write
    env:
      GH_TOKEN: ${{ github.token }}
      GH_REPO: ${{ github.repository }}
      TAG: ${{ github.ref_name }}
    steps:
      - uses: actions/download-artifact@SHA
        with:
          name: pacotes
          path: pacotes
      - run: |
          (cd pacotes && sha256sum -- * > ../SHA256SUMS && mv ../SHA256SUMS .)
          gh release create "$TAG" --verify-tag --draft --title "$TAG" --generate-notes
          gh release upload "$TAG" pacotes/*
          gh release edit "$TAG" --draft=false
```

`ci/release.py` precisa ser escrito para o projeto, com testes: formato da tag, versão em cada manifesto, HEAD igual ao commit da tag e `git merge-base --is-ancestor HEAD origin/main`.

Se a publicação parar no meio, o rascunho fica para investigação. Reexecute só depois de entender a causa. Nunca mova uma tag publicada; corrija com uma nova PATCH.
