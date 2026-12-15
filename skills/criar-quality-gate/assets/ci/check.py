import subprocess
import sys

from ci.changes import changed_paths, contents
from ci.config import CONFIG
from ci.context import arguments, load_event, revisions
from ci.policy import is_source, missing_checks, size_problem
from ci.refs import pull_request_problem


def inspect_files(base, head):
    problems = []
    for path, old_path in changed_paths(base, head):
        if not is_source(path, CONFIG):
            continue
        before = contents(base, old_path) if old_path else None
        problem = size_problem(path, before, contents(head, path), CONFIG.line_limit)
        if problem:
            problems.append(problem)
    return problems


def inspect_request(event):
    request = event.get("pull_request")
    if request is None:
        return []
    problem = pull_request_problem(event)
    missing = missing_checks(request.get("body") or "", CONFIG.checks)
    return ([problem] if problem else []) + [f"Checklist do PR pendente: {label}." for label in missing]


def main():
    event = load_event()
    base, head = revisions(arguments().parse_args(), event)
    subprocess.run(["git", "diff", "--check", *([base, head] if head else [base])], check=True)
    problems = inspect_files(base, head) + inspect_request(event)
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        return 1
    print("Convenções do projeto e checklist do PR aprovados.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
