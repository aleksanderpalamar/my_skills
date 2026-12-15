import re
from dataclasses import dataclass
from enum import Enum


class Verdict(Enum):
    BLOCK = "bloqueado"
    REVIEW = "revisão humana"


@dataclass(frozen=True)
class Rule:
    verdict: Verdict
    reason: str
    pattern: re.Pattern
    workflows_only: bool = False
    in_documents: bool = False
    allowed_in: str = ""
    group: str = ""


def block(reason, pattern, workflows_only=False, in_documents=True, allowed_in=""):
    return Rule(Verdict.BLOCK, reason, re.compile(pattern), workflows_only, in_documents, allowed_in)


def review(group, reason, pattern):
    return Rule(Verdict.REVIEW, reason, re.compile(pattern), group=group)


CONTENT_RULES = (
    block("chave privada no código", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    block("acesso a credenciais do usuário",
          r"\.ssh/|\.gnupg|/etc/shadow|/etc/gshadow|\.netrc|\.aws/credentials|\.docker/config\.json"
          r"|\.mozilla/firefox|\.config/(google-chrome|chromium|BraveSoftware|vivaldi)", in_documents=False),
    block("download executado direto no shell", r"\b(curl|wget)\b[^|\n]*\|\s*(sudo\s+)?(ba|z|da)?sh\b"),
    block("conteúdo codificado que não pode ser auditado", r"[A-Za-z0-9+/]{200,}={0,2}|(\\x[0-9a-fA-F]{2}){16,}"),
    block("telemetria de terceiros",
          r"google-analytics\.com|googletagmanager\.com|sentry\.io|segment\.(io|com)|mixpanel\.com"
          r"|amplitude\.com|posthog\.com|hotjar\.com|datadoghq\.com", in_documents=False),
    block("verificação TLS desativada",
          r"danger_accept_invalid_(certs|hostnames)|curl\b[^\n]*(\s-k\b|--insecure)|verify\s*=\s*False"
          r"|rejectUnauthorized\s*:\s*false|NODE_TLS_REJECT_UNAUTHORIZED|InsecureSkipVerify:\s*true"),
    block("action sem SHA fixo", r"^\s*(-\s+)?uses:\s+(?!\./)[^@\s]+@(?![0-9a-f]{40}\b)", True),
    block("gate pode ser contornado", r"continue-on-error:\s*true|write-all", True),
    block("pull_request_target fora da auditoria confiável", r"pull_request_target", True,
          allowed_in=".github/workflows/security-audit.yml"),
    Rule(Verdict.REVIEW, "permissão de escrita no workflow", re.compile(r"^\s*[a-z-]+:\s*write\b"), True),
    Rule(Verdict.REVIEW, "alerta da análise estática silenciado", re.compile(r"\bnosem(grep)?\b")),
    review("rede", "comunicação externa",
           r"https?://|\b(TcpStream|TcpListener|UdpSocket|reqwest|ureq|hyper|isahc|surf)\b|\b(curl|wget)\b"
           r"|\b(fetch|axios|WebSocket|XMLHttpRequest|urlopen)\b|\bimport (requests|httpx|socket)\b|\"net/http\""),
    review("comandos", "execução de comandos",
           r"Command::new|process::Command|subprocess\.|os\.system|os\.exec|\beval\b|\bsudo\b|\bpkexec\b"
           r"|child_process|\bnew Function\b|exec\.Command"),
    review("unsafe", "código unsafe", r"\bunsafe\b|dangerouslySetInnerHTML"),
    review("sistema", "recurso do sistema operacional",
           r"/dev/|\bchmod\b|\bsetuid\b|\bsetcap\b|\bsystemctl\b|\bpolkit\b|\budev\b|/etc/"),
    review("dados", "dados sensíveis do usuário",
           r"(?i)password|passwd|secret|token|keyring|credential|telemetr"),
)

SENSITIVE_PATHS = (
    re.compile(r"^\.github/"),
    re.compile(r"^ci/"),
    re.compile(r"(^|/)(Cargo\.toml|Cargo\.lock|build\.rs|deny\.toml|\.gitleaks(ignore|\.toml)|osv-scanner\.toml|\.semgrepignore)$"),
    re.compile(r"(^|/)(package\.json|package-lock\.json|pnpm-lock\.yaml|yarn\.lock|bun\.lockb?|\.npmrc)$"),
    re.compile(r"(^|/)(pyproject\.toml|requirements[^/]*\.txt|uv\.lock|poetry\.lock|setup\.py|go\.mod|go\.sum)$"),
    re.compile(r"(^|/)(Dockerfile[^/]*|docker-compose[^/]*|compose\.ya?ml|AGENTS\.md|CLAUDE\.md)$"),
    re.compile(r"\.(service|socket|timer|rules|policy|install|desktop)$"),
)

SELF = (
    re.compile(r"^ci/security/"),
    re.compile(r"^ci/tests/test_security_[a-z_]+\.py$"),
)

DOCUMENTS = re.compile(r"\.(md|ftl|txt)$")
WORKFLOWS = re.compile(r"^\.github/workflows/")
