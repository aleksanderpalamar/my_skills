import json
import subprocess


NOT_OPEN_SOURCE = {"other", "cc0-1.0", "cc-by-4.0", "cc-by-sa-4.0", "wtfpl"}


def describe(root):
    try:
        result = subprocess.run(["gh", "repo", "view", "--json", "visibility,licenseInfo"],
                                cwd=root, capture_output=True, text=True, check=False)
    except FileNotFoundError:
        return {}
    return json.loads(result.stdout) if result.returncode == 0 else {}


def codeql_allowed(details):
    key = (details.get("licenseInfo") or {}).get("key") or "other"
    return details.get("visibility") == "PUBLIC" and key not in NOT_OPEN_SOURCE


def reason(details):
    if not details:
        return "Repositório não encontrado no GitHub: o plano usa Semgrep."
    if codeql_allowed(details):
        return "Repositório público com licença open source: o plano usa CodeQL."
    return "Repositório privado ou sem licença open source reconhecida: o plano usa Semgrep."
