import subprocess
import sys
from pathlib import Path, PurePosixPath

from ci.changes import changed_paths
from ci.config import CONFIG
from ci.context import arguments, load_event, revisions
from ci.policy import vendored


def selected(paths, rule, folders):
    root = rule.get("diretorio", ".")
    return [
        f"./{PurePosixPath(path).relative_to(root)}" for path in paths
        if PurePosixPath(path).is_relative_to(root)
        and Path(path).suffix in rule["extensoes"] and not vendored(path, folders)
    ]


def failures(paths, rules, folders):
    failed = []
    for rule in rules:
        files = selected(paths, rule, folders)
        if not files:
            continue
        result = subprocess.run([*rule["comando"], *files], cwd=rule.get("diretorio", "."), check=False)
        if result.returncode != 0:
            failed.append(f"Formatação divergente: {' '.join(rule['comando'][:3])}")
    return failed


def main():
    parser = arguments()
    parser.add_argument("job")
    options = parser.parse_args()
    paths = [path for path, _ in changed_paths(*revisions(options, load_event()))]
    rules = [rule for rule in CONFIG.formats if rule["job"] == options.job]
    failed = failures(paths, rules, CONFIG.vendored)
    for problem in failed:
        print(problem, file=sys.stderr)
    if failed:
        return 1
    print("Formatação dos arquivos alterados aprovada.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
