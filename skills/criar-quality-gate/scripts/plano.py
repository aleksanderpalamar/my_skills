import json
import re
import subprocess

from detectar import DETECTORS, manifests
from repositorio import codeql_allowed


CHECKLIST = {
    "Escopo e branch": "usei uma branch própria e mantive as mudanças no escopo solicitado.",
    "Código e erros": "responsabilidades claras, sem duplicação e com as falhas esperadas tratadas.",
    "Testes": "cobri os comportamentos relevantes e as regressões, sem novos avisos.",
    "Versão e pacotes": "avaliei o impacto SemVer, a compatibilidade e os dados existentes.",
    "Segurança": "segui o `ci/SECURITY-GATE.md`; alterações sensíveis aguardam revisão humana.",
}
SEMGREP = {"rust": ["rust"], "node": ["javascript", "typescript"], "python": ["python"], "go": ["go"]}
CI_SOURCES = [".py", ".sh", ".yml", ".yaml"]


def toml_value(value):
    if isinstance(value, dict):
        return "{ " + ", ".join(f"{key} = {toml_value(item)}" for key, item in value.items()) + " }"
    if isinstance(value, list):
        return "[" + ", ".join(toml_value(item) for item in value) + "]"
    return json.dumps(value, ensure_ascii=False)


def table(header, values):
    return f"{header}\n" + "".join(f"{key} = {toml_value(value)}\n" for key, value in values.items())


def git(root, *arguments):
    result = subprocess.run(["git", "-C", str(root), *arguments], capture_output=True, text=True, check=False)
    return result.stdout.strip() if result.returncode == 0 else ""


def default_branch(root):
    remote = git(root, "symbolic-ref", "--short", "refs/remotes/origin/HEAD").removeprefix("origin/")
    known = [name for name in ("main", "master") if git(root, "rev-parse", "--verify", f"refs/heads/{name}")]
    return remote or next(iter(known), "main")


def identifier(folder, language):
    if folder == ".":
        return language
    return re.sub(r"[^a-z0-9]+", "-", folder.lower()).strip("-") + f"-{language}"


def job(folder, language, details):
    identity = identifier(folder, language)
    values = {"id": identity, "nome": identity.replace("-", " ").title(), "linguagem": language,
              "versao": details["versao"], "diretorio": folder, "pacotes_apt": [], "minutos": 60}
    if "matriz" in details:
        values["matriz"] = details["matriz"]
    text = table("[[jobs]]", values)
    if "formato" in details:
        text += table("[jobs.formato]", details["formato"])
    return text + "".join(table("[[jobs.passos]]", step) for step in details["passos"])


def static_analysis(found, details):
    if codeql_allowed(details):
        return {"codeql": sorted({item["codeql"] for *_, item in found} | {"python", "actions"}), "semgrep": []}
    groups = {group for _, language, _ in found for group in SEMGREP[language]}
    return {"codeql": [], "semgrep": sorted(groups | {"python", "yaml/github-actions", "dockerfile"})}


def detect(root, details):
    found = [(folder, language, DETECTORS[language](path)) for folder, language, path in manifests(root)]
    extensions = sorted({extension for *_, item in found for extension in item["extensoes"]} | set(CI_SOURCES))
    sections = [
        table("[projeto]", {"nome": root.name, "branch": default_branch(root)}),
        table("[gate]", {"limite_linhas": 200, "extensoes": extensions, "nomes": ["PKGBUILD"],
                         "terceiros": ["third_party", "vendor"]}),
        table("[gate.checklist]", {json.dumps(key, ensure_ascii=False): text for key, text in CHECKLIST.items()}),
        table("[seguranca]", {"auditoria": True, **static_analysis(found, details),
                              "revisao": ["rede", "comandos", "unsafe", "sistema", "dados"], "caminhos_sensiveis": []}),
    ]
    return "\n".join(sections + [job(*item) for item in found])


def validate(plan):
    jobs = plan.get("jobs", [])
    identities = [item["id"] for item in jobs]
    if not jobs:
        raise ValueError("O plano não tem nenhum job; declare ao menos um em [[jobs]].")
    if len(set(identities)) != len(identities) or {"standards", "security", "quality-gate"} & set(identities):
        raise ValueError("Cada job precisa de um id único, diferente de standards, security e quality-gate.")
    for item in jobs:
        if not re.fullmatch(r"[a-z][a-z0-9-]*", item["id"]):
            raise ValueError(f"Id de job inválido: {item['id']}.")
        if item["linguagem"] in DETECTORS and not item["versao"]:
            raise ValueError(f"O job {item['id']} está sem versão da linguagem.")
        if not any(step["nome"].startswith("Test") for step in item.get("passos", [])):
            raise ValueError(f"O job {item['id']} não tem um passo de teste (nome começando com Test).")
    if "DEFINIR" in json.dumps(plan):
        raise ValueError("O plano ainda tem valores DEFINIR.")
