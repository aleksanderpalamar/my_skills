import json
import re
import shutil
import subprocess
import tomllib


IGNORED = {"node_modules", "target", "dist", "build", "vendor", "third_party", ".git", ".venv", "venv"}
MANIFESTS = {"Cargo.toml": "rust", "package.json": "node", "pyproject.toml": "python",
             "requirements.txt": "python", "go.mod": "go"}


def manifests(root):
    found = {}
    for path in sorted(root.glob("*")) + sorted(root.glob("*/*")):
        if path.name not in MANIFESTS or IGNORED & set(path.relative_to(root).parts):
            continue
        folder = path.parent.relative_to(root).as_posix()
        found.setdefault((folder, MANIFESTS[path.name]), path.parent)
    top = {language for folder, language in found if folder == "."}
    return [(folder, language, path) for (folder, language), path in found.items()
            if folder == "." or language not in top]


def output(*command):
    if shutil.which(command[0]) is None:
        return ""
    return subprocess.run(command, capture_output=True, text=True, check=False).stdout.strip()


def number(text):
    found = re.search(r"\d+(\.\d+)+|\d+", text)
    return found[0] if found else ""


def first_line(*paths):
    return next((number(path.read_text()) for path in paths if path.is_file()), "")


def rust(path):
    manifest = tomllib.loads((path / "Cargo.toml").read_text())
    scope = " --workspace" if "workspace" in manifest else ""
    locked = " --locked" if (path / "Cargo.lock").is_file() else ""
    edition = manifest.get("workspace", {}).get("package", {}).get("edition")
    local = manifest.get("package", {}).get("edition")
    edition = local if isinstance(local, str) else edition or "2021"
    profile = "${{ matrix.perfil == 'release' && ' --release' || '' }}"
    cargo = lambda action, rest="": f"cargo {action}{locked}{scope}{rest}"
    return {
        "versao": first_line(path / "rust-toolchain.toml", path / "rust-toolchain") or number(output("rustc", "--version")),
        "matriz": ["debug", "release"],
        "passos": [
            {"nome": "Compilar", "comando": cargo("build", profile)},
            {"nome": "Testar", "comando": cargo("test", profile)},
            {"nome": "Clippy sem avisos", "comando": cargo("clippy", " --all-targets -- -D warnings"), "perfil": "debug"},
            {"nome": "Documentação", "comando": "RUSTDOCFLAGS='-D warnings' " + cargo("doc", " --no-deps"), "perfil": "debug"},
        ],
        "formato": {"extensoes": [".rs"], "comando": ["rustfmt", "--check", "--edition", edition, "--config", "skip_children=true"]},
        "extensoes": [".rs"], "codeql": "rust",
    }


def node_manager(path, manifest):
    declared = manifest.get("packageManager", "").split("+")[0]
    if "@" in declared:
        return tuple(declared.rsplit("@", 1))
    locks = {"pnpm-lock.yaml": "pnpm", "yarn.lock": "yarn", "bun.lock": "bun", "bun.lockb": "bun"}
    name = next((manager for lock, manager in locks.items() if (path / lock).is_file()), "npm")
    return name, number(output(name, "--version"))


def node_install(path, name, version):
    if name == "npm":
        return [{"nome": "Instalar dependências", "comando": "npm ci" if (path / "package-lock.json").is_file() else "npm install"}]
    frozen = "--frozen-lockfile"
    return [{"nome": f"Instalar {name}", "comando": f"npm install --global {name}@{version or 'DEFINIR'}"},
            {"nome": "Instalar dependências", "comando": f"{name} install {frozen}"}]


def node(path):
    manifest = json.loads((path / "package.json").read_text())
    scripts, name_version = manifest.get("scripts", {}), node_manager(path, manifest)
    dependencies = {**manifest.get("dependencies", {}), **manifest.get("devDependencies", {})}
    labels = {"lint": "Lint", "typecheck": "Tipos", "test": "Testar", "build": "Compilar"}
    usable = [key for key in labels if key in scripts and "no test specified" not in scripts[key]]
    steps = node_install(path, *name_version) if dependencies else []
    steps += [{"nome": labels[key], "comando": f"{name_version[0]} run {key}"} for key in usable]
    engine = number(manifest.get("engines", {}).get("node", ""))
    plan = {"versao": first_line(path / ".nvmrc", path / ".node-version") or engine or number(output("node", "--version")).split(".")[0],
            "passos": steps, "extensoes": [".js", ".jsx", ".mjs", ".ts", ".tsx"], "codeql": "javascript-typescript"}
    if "prettier" in dependencies:
        plan["formato"] = {"extensoes": [*plan["extensoes"], ".css", ".json"], "comando": ["npx", "--no-install", "prettier", "--check"]}
    return plan


def pip_target(path):
    requirements = [name for name in ("requirements.txt", "requirements-dev.txt") if (path / name).is_file()]
    if requirements:
        return " ".join(f"-r {name}" for name in requirements)
    manifest = tomllib.loads((path / "pyproject.toml").read_text())
    if "dev" in manifest.get("dependency-groups", {}):
        return ". --group dev"
    extras = manifest.get("project", {}).get("optional-dependencies", {})
    extra = next((name for name in ("dev", "test", "tests") if name in extras), None)
    return f"'.[{extra}]'" if extra else "."


def python(path):
    source = "\n".join(file.read_text() for file in path.glob("*") if file.name in
                       {"pyproject.toml", "requirements.txt", "requirements-dev.txt", "ruff.toml"})
    managed = (path / "uv.lock").is_file()
    prefix = "uv run " if managed else ""
    steps = [{"nome": "Instalar uv", "comando": f"pip install uv=={number(output('uv', '--version')) or 'DEFINIR'}"},
             {"nome": "Instalar dependências", "comando": "uv sync --locked --all-groups"}]
    if not managed:
        steps = [{"nome": "Instalar dependências", "comando": f"pip install {pip_target(path)}"}]
    tools = {"ruff": ("Lint", "ruff check ."), "mypy": ("Tipos", "mypy ."), "pytest": ("Testar", "pytest")}
    steps += [{"nome": label, "comando": prefix + command} for tool, (label, command) in tools.items() if tool in source]
    plan = {"versao": first_line(path / ".python-version") or ".".join(number(output("python3", "--version")).split(".")[:2]),
            "passos": steps, "extensoes": [".py"], "codeql": "python"}
    if "ruff" in source:
        plan["formato"] = {"extensoes": [".py"], "comando": [*prefix.split(), "ruff", "format", "--check"]}
    return plan


def go(path):
    version = re.search(r"^go\s+(\S+)", (path / "go.mod").read_text(), re.M)
    return {
        "versao": version[1] if version else number(output("go", "version")),
        "passos": [{"nome": "Compilar", "comando": "go build ./..."}, {"nome": "Analisar", "comando": "go vet ./..."},
                   {"nome": "Testar", "comando": "go test -race ./..."}],
        "formato": {"extensoes": [".go"], "comando": ["bash", "-c", "test -z \"$(gofmt -l \"$@\" | tee /dev/stderr)\"", "gofmt"]},
        "extensoes": [".go"], "codeql": "go",
    }


DETECTORS = {"rust": rust, "node": node, "python": python, "go": go}
