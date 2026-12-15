import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tomllib

from plano import detect, table, validate
from repositorio import describe, reason
from workflow import render


ASSETS = Path(__file__).resolve().parent.parent / "assets"
EXECUTABLE = {".sh"}


def pinned():
    data = tomllib.loads((ASSETS / "versoes.toml").read_text())
    return {name: f"{name}@{item['sha']}" for name, item in data.items()}


def runtime_config(plan):
    security = plan["seguranca"]
    gate = {"branch": plan["projeto"]["branch"], "limite_linhas": plan["gate"]["limite_linhas"],
            "extensoes": plan["gate"]["extensoes"], "nomes": plan["gate"]["nomes"],
            "terceiros": plan["gate"]["terceiros"], "checklist": list(plan["gate"]["checklist"]),
            "jobs_obrigatorios": ["standards", *[job["id"] for job in plan["jobs"]], "security"]}
    sections = [table("[gate]", gate), table("[seguranca]", {
        "auditoria": security["auditoria"], "revisao": security["revisao"],
        "caminhos_sensiveis": security["caminhos_sensiveis"]})]
    sections += [table("[[formato]]", {"job": job["id"], "diretorio": job["diretorio"], **job["formato"]})
                 for job in plan["jobs"] if "formato" in job]
    return "\n".join(sections)


def ruleset(plan):
    source = json.loads((ASSETS / "github/ruleset.json").read_text())
    source["name"] = f"{plan['projeto']['nome']} Quality Gate"
    checks = next(rule for rule in source["rules"] if rule["type"] == "required_status_checks")
    if not plan["seguranca"]["auditoria"]:
        checks["parameters"]["required_status_checks"].pop()
    return json.dumps(source, indent=2, ensure_ascii=False) + "\n"


def pull_request_template(plan):
    items = "\n".join(f"- [ ] {key}: {text}" for key, text in plan["gate"]["checklist"].items())
    return (ASSETS / "github/pull_request_template.md").read_text().replace("@@CHECKLIST@@", items)


def package(plan):
    languages = {job["linguagem"] for job in plan["jobs"]}
    skipped = set() if "rust" in languages else {"cargo-deny.sh"}
    if languages == {"rust"}:
        skipped.add("osv-scanner.sh")
    if not plan["seguranca"]["semgrep"]:
        skipped |= {"semgrep.sh", "semgrep.lock"}
    return {f"ci/{path.relative_to(ASSETS / 'ci').as_posix()}": path.read_text()
            for path in sorted((ASSETS / "ci").rglob("*"))
            if path.is_file() and "__pycache__" not in path.parts and path.name not in skipped}


def files(plan):
    pins = pinned()
    generated = package(plan)
    generated["ci/gate.toml"] = runtime_config(plan)
    generated[".github/workflows/quality-gate.yml"] = render(plan, pins)
    generated[".github/rulesets/quality-gate.json"] = ruleset(plan)
    generated[".github/pull_request_template.md"] = pull_request_template(plan)
    if plan["seguranca"]["auditoria"]:
        audit = (ASSETS / "github/security-audit.yml").read_text()
        generated[".github/workflows/security-audit.yml"] = audit.replace("@@actions/checkout@@", pins["actions/checkout"])
    if "ci/cargo-deny.sh" in generated:
        for job in plan["jobs"]:
            if job["linguagem"] == "rust":
                generated[(Path(job["diretorio"]) / "deny.toml").as_posix()] = (ASSETS / "deny.toml").read_text()
    return generated


def write(root, generated, mode):
    conflicts = [path for path, text in generated.items()
                 if (root / path).exists() and (root / path).read_text() != text]
    if conflicts and mode is None:
        raise ValueError("Já existem e seriam alterados (nada foi gravado):\n  " + "\n  ".join(conflicts))
    for path, text in generated.items():
        if path in conflicts and mode == "manter":
            print(f"mantido: {path}")
            continue
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
        if target.suffix in EXECUTABLE:
            target.chmod(0o755)
        print(f"gravado: {path}")


def check_versions():
    if shutil.which("gh") is None:
        raise ValueError("O gh é necessário para conferir as versões.")
    data = tomllib.loads((ASSETS / "versoes.toml").read_text())
    divergent = []
    for name, item in data.items():
        result = subprocess.run(["gh", "api", f"repos/{name}/commits/{item['tag']}", "--jq", ".sha"],
                                capture_output=True, text=True, check=True)
        matches = result.stdout.strip() == item["sha"]
        print(f"{name} {item['tag']}: {'confere' if matches else 'DIVERGE'}")
        divergent += [] if matches else [name]
    if divergent:
        raise ValueError("SHA diferente da tag: " + ", ".join(divergent))


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("detectar").add_argument("projeto", type=Path)
    build = commands.add_parser("montar")
    build.add_argument("projeto", type=Path)
    build.add_argument("plano", type=Path)
    build.add_argument("--conflitos", choices=["manter", "substituir"])
    commands.add_parser("versoes")
    options = parser.parse_args()
    try:
        if options.action == "versoes":
            check_versions()
            return 0
        root = options.projeto.resolve(strict=True)
        if options.action == "detectar":
            details = describe(root)
            print(reason(details), file=sys.stderr)
            print(detect(root, details))
            return 0
        plan = tomllib.loads(options.plano.read_text())
        validate(plan)
        write(root, files(plan), options.conflitos)
        return 0
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        print(f"Parou: {error!r}" if isinstance(error, KeyError) else f"Parou: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
