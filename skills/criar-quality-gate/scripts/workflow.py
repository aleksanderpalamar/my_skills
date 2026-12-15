import re


def indent(text, width):
    return "".join(f"{' ' * width}{line}\n" if line else "\n" for line in text.splitlines())


def scalar(command):
    if re.fullmatch(r"[A-Za-z][\w ./=+@^~-]*", command) and "\n" not in command:
        return f" {command}\n"
    return " |\n" + indent(command, 10)


def step(name, command, condition=None, env=None):
    text = f"      - name: {name}\n"
    if condition:
        text += f"        if: {condition}\n"
    if env:
        text += "        env:\n" + "".join(f"          {key}: {value}\n" for key, value in env.items())
    return text + "        run:" + scalar(command)


def action(name, reference, values=None, condition=None):
    text = f"      - name: {name}\n"
    if condition:
        text += f"        if: {condition}\n"
    text += f"        uses: {reference}\n"
    if values:
        text += "        with:\n" + "".join(f"          {key}: {value}\n" for key, value in values.items())
    return text


def checkout(pins):
    return action("Checkout", pins["actions/checkout"], {"fetch-depth": 0, "persist-credentials": "false"})


def rust_setup(job, pins):
    components = "rustup toolchain install \"$RUSTUP_TOOLCHAIN\" --profile minimal --component clippy,rustfmt --no-self-update"
    prefix = "" if job["diretorio"] == "." else job["diretorio"] + "/"
    profile = "-${{ matrix.perfil }}" if "matriz" in job else ""
    key = f"{job['id']}-${{{{ runner.os }}}}-{job['versao']}{profile}-${{{{ hashFiles('{prefix}Cargo.lock') }}}}"
    paths = f"|\n            ~/.cargo/registry\n            ~/.cargo/git/db\n            {prefix}target"
    return step("Instalar Rust", components) + action("Cache", pins["actions/cache"], {"path": paths, "key": key})


def setup(job, pins):
    actions = {"node": ("actions/setup-node", "node-version"), "python": ("actions/setup-python", "python-version"),
               "go": ("actions/setup-go", "go-version")}
    if job["linguagem"] == "rust":
        return rust_setup(job, pins)
    if job["linguagem"] not in actions:
        return ""
    name, option = actions[job["linguagem"]]
    return action(f"Instalar {job['linguagem'].title()}", pins[name], {option: f"'{job['versao']}'"})


def project_job(job, pins):
    matrix = "matriz" in job
    text = f"  {job['id']}:\n    name: {job['nome']}{' (${{ matrix.perfil }})' if matrix else ''}\n"
    text += f"    runs-on: ubuntu-24.04\n    timeout-minutes: {job.get('minutos', 60)}\n"
    if matrix:
        text += f"    strategy:\n      fail-fast: false\n      matrix:\n        perfil: [{', '.join(job['matriz'])}]\n"
    if job["linguagem"] == "rust":
        text += f"    env:\n      RUSTUP_TOOLCHAIN: {job['versao']}\n"
    text += "    steps:\n" + checkout(pins)
    if job.get("pacotes_apt"):
        text += step("Instalar dependências do sistema",
                     f"sudo apt-get update\nsudo apt-get install --no-install-recommends -y {' '.join(job['pacotes_apt'])}")
    text += setup(job, pins)
    first = f"matrix.perfil == '{job['matriz'][0]}'" if matrix else None
    for item in job["passos"]:
        condition = f"matrix.perfil == '{item['perfil']}'" if "perfil" in item else None
        rendered = step(item["nome"], item["comando"], condition)
        if job["diretorio"] != ".":
            rendered = rendered.replace("        run:", f"        working-directory: {job['diretorio']}\n        run:", 1)
        text += rendered
    if "formato" in job:
        text += step("Formatação dos arquivos alterados", f"python3 -m ci.format {job['id']}", first)
    return text


def standards(pins):
    return ("  standards:\n    name: Convenções\n    runs-on: ubuntu-24.04\n    timeout-minutes: 15\n    steps:\n"
            + checkout(pins)
            + step("Validar workflows com actionlint", "bash ci/actionlint.sh")
            + step("Testar as regras do gate", "python3 -m unittest discover -s ci/tests -v")
            + step("Validar alterações e checklist do PR", "python3 -m ci.check")
            + step("Validar sintaxe dos scripts", "bash -n ci/*.sh"))


def dependency_steps(plan, always):
    text, languages = "", {job["linguagem"] for job in plan["jobs"]}
    for job in plan["jobs"]:
        if job["linguagem"] == "rust":
            text += step(f"Instalar Rust para {job['id']}",
                         f"rustup toolchain install {job['versao']} --profile minimal --no-self-update", always)
            text += step(f"Analisar dependências de {job['id']} com cargo-deny",
                         f"bash ci/cargo-deny.sh '{job['diretorio']}'", always, {"RUSTUP_TOOLCHAIN": job["versao"]})
    if languages - {"rust"}:
        text += step("Analisar dependências com osv-scanner", "bash ci/osv-scanner.sh", always)
    return text


def codeql_steps(languages, pins, always):
    if not languages:
        return ""
    reference = pins["github/codeql-action"].split("@")
    part = lambda name: f"{reference[0]}/{name}@{reference[1]}"
    values = {"languages": ", ".join(languages)}
    if "go" not in languages:
        values["build-mode"] = "none"
    text = action("Iniciar CodeQL", part("init"), values, always)
    if "go" in languages:
        text += action("Compilar para o CodeQL", part("autobuild"), None, always)
    text += action("Analisar código com CodeQL", part("analyze"),
                   {"upload": "never", "output": "${{ runner.temp }}/codeql"}, always)
    return text + step("Reprovar falhas de segurança do CodeQL", 'python3 -m ci.security sarif "$RUNNER_TEMP/codeql"', always)


def semgrep_steps(groups, always):
    if not groups:
        return ""
    return (step("Analisar código com Semgrep", f'bash ci/semgrep.sh "$RUNNER_TEMP/semgrep" {" ".join(groups)}', always)
            + step("Reprovar falhas de segurança do Semgrep", 'python3 -m ci.security sarif "$RUNNER_TEMP/semgrep"', always))


def security(plan, pins):
    always = "${{ !cancelled() }}"
    return ("  security:\n    name: Segurança\n    runs-on: ubuntu-24.04\n    timeout-minutes: 60\n"
            "    permissions:\n      contents: read\n      actions: read\n    steps:\n" + checkout(pins)
            + step("Detectar credenciais com gitleaks", "bash ci/gitleaks.sh")
            + dependency_steps(plan, always) + codeql_steps(plan["seguranca"]["codeql"], pins, always)
            + semgrep_steps(plan["seguranca"]["semgrep"], always))


def final(jobs):
    names = {job: job.upper().replace("-", "_") + "_RESULT" for job in jobs}
    env = {name: f"${{{{ needs.{job}.result }}}}" for job, name in names.items()}
    checks = " && ".join(f'"${name}" == success' for name in names.values())
    return ("  quality-gate:\n    name: Quality Gate\n    runs-on: ubuntu-24.04\n    timeout-minutes: 5\n"
            f"    if: always()\n    needs: [{', '.join(jobs)}]\n    permissions: {{}}\n    steps:\n"
            + step("Exigir sucesso de todas as verificações", f"[[ {checks} ]]", env=env))


def render(plan, pins):
    jobs = ["standards", *[job["id"] for job in plan["jobs"]], "security"]
    header = f"""name: Quality Gate

on:
  pull_request:
    types: [opened, synchronize, reopened, edited, ready_for_review]
  push:
    branches: [{plan['projeto']['branch']}]
  merge_group:
  workflow_dispatch:
  workflow_call:

permissions:
  contents: read

concurrency:
  group: quality-${{{{ github.event.pull_request.number || github.ref }}}}
  cancel-in-progress: true

env:
  CARGO_TERM_COLOR: always
  CARGO_BUILD_JOBS: 2
  CARGO_INCREMENTAL: 0
  RUST_BACKTRACE: 1
  PYTHONDONTWRITEBYTECODE: 1

defaults:
  run:
    shell: bash

jobs:
"""
    if not any(job["linguagem"] == "rust" for job in plan["jobs"]):
        header = re.sub(r"  (CARGO|RUST)_.*\n", "", header)
    blocks = [standards(pins), *[project_job(job, pins) for job in plan["jobs"]], security(plan, pins), final(jobs)]
    return header + "\n".join(blocks)
