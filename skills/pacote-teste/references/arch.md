# Arch Linux com makepkg

Ajuste `NOME`, versão, revisão e o caminho do PKGBUILD ao projeto.

```bash
RAIZ="$(git rev-parse --show-toplevel)"
D="$RAIZ/dist/local-packages-0.34.0-4"
mkdir -p "$D"
git worktree add --detach "$D/source" <branch-ou-commit>
git -C "$D/source" merge --no-edit <outra-branch>
sed -i 's/^pkgrel=.*/pkgrel=4/' "$D/source/packaging/arch/PKGBUILD"
grep '^pkg\(ver\|rel\)=' "$D/source/packaging/arch/PKGBUILD"
git -C "$D/source" commit -qam "pacote local: 0.34.0-4"
```

O commit importa quando o `source` do PKGBUILD usa o próprio Git: o makepkg compila o commit, não os arquivos soltos. Veja o `source=` antes.

Compilar, pela ferramenta de segundo plano do agente:

```bash
cd "$D/source/packaging/arch" && PKGDEST="$D" CARGO_BUILD_JOBS=2 MAKEFLAGS=-j2 RUST_TEST_THREADS=2 \
  systemd-run --user --scope -q -p MemoryMax=4G nice -n 10 \
  makepkg --force --cleanbuild --noconfirm > "$D/build.log" 2>&1; echo "saida $?"
```

Não use `( ... ) &` no zsh: ele soma 5 ao `nice` e pode quebrar testes que dependem de prioridade.

Conferir e limpar:

```bash
cd "$D" && sha256sum *.pkg.tar.zst > SHA256SUMS
pacman -Qip NOME-0.34.0-4-x86_64.pkg.tar.zst
pacman -Qlp NOME-0.34.0-4-x86_64.pkg.tar.zst
rm -rf "$D/source/packaging/arch/src" "$D/source/packaging/arch/pkg" "$D/source/target"
```

Instalação (o usuário roda), com todos os subpacotes que mudaram e sem o `-debug`:

```bash
sudo pacman -U /caminho/absoluto/NOME-0.34.0-4-x86_64.pkg.tar.zst
```
