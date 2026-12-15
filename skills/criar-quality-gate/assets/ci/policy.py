import re
from pathlib import Path, PurePosixPath


def vendored(path, folders):
    return any(PurePosixPath(path).is_relative_to(folder) for folder in folders)


def is_source(path, config):
    if vendored(path, config.vendored):
        return False
    return Path(path).suffix in config.extensions or Path(path).name in config.names


def size_problem(path, before, after, maximum):
    previous = len(before.splitlines()) if before is not None else 0
    current = len(after.splitlines())
    limit = max(maximum, previous)
    if current <= limit:
        return None
    return f"{path}: {current} linhas; limite {limit}. Divida responsabilidades em módulos coesos."


def next_fence(current, marker):
    if current is None:
        return marker
    if marker[0] == current[0] and len(marker) >= len(current):
        return None
    return current


def unfenced(body):
    fence = None
    for line in body.splitlines():
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker:
            fence = next_fence(fence, marker[1])
            continue
        if fence is None:
            yield line


def missing_checks(body, checks):
    visible = re.sub(r"<!--[\s\S]*?(?:-->|\Z)", "", body)
    text = "\n".join(unfenced(visible))
    return [
        label for label in checks
        if not re.search(rf"^ {{0,3}}- \[[xX]\] {re.escape(label)}:", text, re.M)
    ]
