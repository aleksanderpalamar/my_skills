import argparse
import subprocess
import sys

from ci.config import CONFIG
from ci.context import load_event
from ci.security.approval import LABEL, approved
from ci.security.audit import Finding, audit
from ci.security.diff import added_lines
from ci.security.github import GitHub
from ci.security.integrity import gate_broken
from ci.security.rules import Verdict
from ci.security.sarif import blocking, reports, warnings


def changed(base, head):
    output = subprocess.check_output(["git", "diff", "--name-only", "--no-renames", "-z", base, head], text=True)
    return [path for path in output.split("\0") if path]


def reader(head):
    def read(path):
        result = subprocess.run(["git", "show", f"{head}:{path}"], capture_output=True, text=True)
        return result.stdout if result.returncode == 0 else None
    return read


def integrity(head):
    return [Finding(Verdict.BLOCK, path, 0, "verificação de segurança removida ou alterada")
            for path in gate_broken(reader(head), CONFIG.required_jobs)]


def human_approval(event):
    request = event.get("pull_request")
    if request is None:
        return True
    github = GitHub.from_env()
    if github is None:
        return False
    events = github.label_events(request["number"])
    return approved(events, github.pushed_at(request["head"]["sha"]), github.maintainer)


def report(findings):
    for finding in findings:
        print(finding.describe(), file=sys.stderr)


def merge_base(base, head):
    return subprocess.check_output(["git", "merge-base", base, head], text=True).strip()


def run_audit(arguments):
    head = arguments.head
    base = merge_base(arguments.base, head)
    findings = audit(added_lines(base, head), changed(base, head),
                     CONFIG.review, CONFIG.sensitive) + integrity(head)
    report(findings)
    verdicts = {finding.verdict for finding in findings}
    if Verdict.BLOCK in verdicts:
        print("Reprovado: alteração proibida pela política de segurança.", file=sys.stderr)
        return 1
    if Verdict.REVIEW in verdicts and not human_approval(load_event()):
        print(f"Bloqueado: alterações sensíveis exigem o label '{LABEL}' aplicado por um mantenedor "
              "humano depois do último push.", file=sys.stderr)
        return 1
    print("Auditoria de segurança aprovada.")
    return 0


def run_sarif(arguments):
    found_reports = reports(arguments.directory)
    if not found_reports:
        print("Reprovado: a análise estática não gerou relatório.", file=sys.stderr)
        return 1
    for item in (item for report in found_reports for item in warnings(report)):
        print(f"[aviso] {item}")
    found = [item for report in found_reports for item in blocking(report)]
    for item in found:
        print(f"[bloqueado] {item}", file=sys.stderr)
    if found:
        print("Reprovado: a análise estática encontrou falhas de segurança.", file=sys.stderr)
        return 1
    print("Análise estática sem falhas de segurança.")
    return 0


def main():
    parser = argparse.ArgumentParser(prog="ci.security")
    commands = parser.add_subparsers(dest="command", required=True)
    audit_command = commands.add_parser("audit")
    audit_command.add_argument("--base", required=True)
    audit_command.add_argument("--head", default="HEAD")
    audit_command.set_defaults(handler=run_audit)
    sarif_command = commands.add_parser("sarif")
    sarif_command.add_argument("directory")
    sarif_command.set_defaults(handler=run_sarif)
    arguments = parser.parse_args()
    return arguments.handler(arguments)


if __name__ == "__main__":
    sys.exit(main())
