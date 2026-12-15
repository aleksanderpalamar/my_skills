# Security Quality Gate — Integridade e proteção de dados

Esta regra é rigorosa e tem como objetivo garantir a segurança e a integridade do código-fonte, sendo obrigatória para todos os Pull Requests, independentemente de serem novas funcionalidades, correções de bugs, refatorações ou atualizações de dependências.

Todo Pull Request deverá ser submetido a uma auditoria de segurança, sendo automaticamente reprovado caso seja identificado:

- Código malicioso de qualquer natureza.
- Coleta, armazenamento ou transmissão não autorizada de dados do usuário.
- Exfiltração de informações, credenciais, tokens, senhas ou chaves criptográficas.
- Telemetria não autorizada.
- Backdoors ou mecanismos de acesso não autorizado.
- Execução de comandos ou processos sem autorização.
- Comunicação externa sem finalidade legítima e devidamente justificada.
- Código ofuscado cuja finalidade não possa ser auditada.
- Dependências comprometidas, maliciosas ou com vulnerabilidades críticas não mitigadas.
- Alterações que enfraqueçam ou contornem os mecanismos de segurança existentes.
- Acesso indevido a arquivos, dispositivos, processos ou recursos do sistema operacional.

## Critérios obrigatórios de validação

- Análise estática de segurança (SAST).
- Análise de dependências e vulnerabilidades (SCA).
- Detecção de credenciais e informações sensíveis (Secret Scanning).
- Auditoria das alterações introduzidas pelo Pull Request.
- Verificação de permissões e comunicações externas.
- Testes de segurança e de regressão, quando aplicáveis.
- Revisão humana obrigatória para alterações consideradas sensíveis.

## Política de aprovação

- Tolerância zero para código malicioso.
- Tolerância zero para coleta ou transmissão não autorizada de dados.
- Na presença de comportamento suspeito não esclarecido, o Pull Request deverá permanecer bloqueado.
- A ausência ou falha de uma verificação obrigatória deverá impedir o merge.
- Nenhum desenvolvedor, agente de IA ou automação poderá ignorar, desabilitar ou contornar este Quality Gate.
- A aprovação funcional do código não substitui a aprovação de segurança.

**A segurança, a privacidade e a integridade dos dados do usuário são requisitos inegociáveis do projeto.**

## Implementação

O job **Segurança** do `.github/workflows/quality-gate.yml` é dependência do check obrigatório
**Quality Gate**. O workflow `.github/workflows/security-audit.yml` gera o check obrigatório
**Auditoria de segurança**. Falha, cancelamento ou ausência de qualquer um impede o merge.

| Critério | Verificação |
|---|---|
| SAST | CodeQL, com reprovação a partir de severidade 4.0 ou nível `error`; ou Semgrep, com reprovação de `error` com confiança média ou alta e `warning` com confiança alta |
| SCA | cargo-deny ou osv-scanner, conforme a linguagem |
| Secret scanning | gitleaks em todo o histórico |
| Auditoria das alterações | `python3 -m ci.security audit`, sobre as linhas adicionadas e os arquivos alterados |
| Revisão humana | Label `security-reviewed` |

As regras estão em `ci/security/rules.py`; os grupos de revisão ativos e os caminhos sensíveis
extras, em `ci/gate.toml`.

### Revisão humana

O label `security-reviewed` só vale se for aplicado depois do último push, por uma pessoa com
papel admin ou maintain. Um push novo invalida a revisão: remova e aplique o label de novo depois
de revisar. Agentes de IA e automações nunca aplicam esse label.

### Integridade do auditor

A auditoria roda em `pull_request_target`, com o workflow, o código de `ci/` e o `ci/gate.toml` da
**base**. O PR é buscado só como dados e nenhum código dele é executado nesse job. Mudanças no
auditor passam a valer depois do merge.
