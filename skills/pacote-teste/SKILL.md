---
name: pacote-teste
description: 'Gera um pacote local numerado para o usuário instalar e testar antes do merge ou da release, combinando branches quando preciso, com CPU e memória limitadas, checksums, roteiro de teste, comando de instalação e limpeza no final. Use quando o usuário pedir explicitamente um pacote ou build local - "gere o pacote local para eu testar", "gera o -15", "pode gerar o 0.34.0-3", "aquele pacotinho". Não use depois de uma correção ou verificação sem pedido, nem quando o pedido for uma release.'
---

# Pacote de teste

O usuário testa na máquina de uso diário. O pacote precisa ter exatamente o que ele espera, não travar o PC enquanto compila e não encher o disco. Gerar é autorizado; instalar, publicar, mesclar e criar tag de versão não são.

## Passos

1. **Definir versão e conteúdo.** A versão é a do manifesto, com a próxima revisão (`0.34.0-3` → `0.34.0-4`). Confira as pastas existentes em `dist/`. Se o número pedido já existe ou volta atrás, aponte antes de compilar.

   Pergunte-se o que está instalado hoje. Se a versão instalada tem uma branch ainda fora da main, deixá-la de fora faz o usuário perder algo que já estava usando. Diga quais branches entram.

2. **Conferir o disco** com `df -h`. Um pacote anterior falhou com o disco cheio. Se faltar espaço, liste o que pode sair e peça autorização; não apague pacotes antigos por conta própria.

3. **Montar a fonte isolada** em `dist/local-packages-<versão>-<revisão>/source`, uma worktree separada. Mescle ali as branches pedidas. Essa combinação é só local: nunca dê push nela. Se houver mudança sem commit que deveria entrar, pergunte antes.

4. **Compilar com limite e em segundo plano,** com a saída em `build.log`. O padrão é 2 jobs, `nice 10` e 4 GB:

   ```bash
   systemd-run --user --scope -q -p MemoryMax=4G nice -n 10 <comando-de-build>
   ```

   Use o comando da seção "Comandos do projeto" do `AGENTS.md`. Para Arch/`makepkg`, leia `references/arch.md`. Avise quando terminar, com sucesso ou falha. Se perguntarem quanto falta, leia o `build.log` e responda com a etapa atual.

5. **Verificar o resultado.** Saída zero não basta: confira se os arquivos existem, nome, versão e revisão, e se o que mudou está no pacote. Gere o `SHA256SUMS`.

6. **Escrever `ROTEIRO-DE-VALIDACAO.md`** ao lado dos pacotes: fonte (branches, PRs e commit), comando de instalação, o que reiniciar e uma lista curta de verificações por mudança, com o resultado esperado. Inclua o que não deveria mudar, para pegar regressão.

7. **Limpar** os restos da compilação desta fonte e das worktrees compiladas. Mantenha pacotes, `SHA256SUMS`, `build.log` e roteiro. Não mexa em builds em andamento.

8. Registre no `Note.md`, se o projeto tiver um.

## Resposta final

- O comando de instalação com **caminhos absolutos e conferidos com `ls`**: caminho errado já fez a instalação falhar.
- O que reiniciar: app, sessão ou PC. Diga claramente quando reabrir o app não basta. Muita "correção que não funcionou" era processo antigo ainda rodando.
- O que testar, em poucas linhas, e o que você não conseguiu verificar.

## Se o usuário disser que não funcionou

Antes de mexer no código, confira a versão instalada e se o processo em execução começou depois da instalação (`ps -o lstart= -p <pid>`).
