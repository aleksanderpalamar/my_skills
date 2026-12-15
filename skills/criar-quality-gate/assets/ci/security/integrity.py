import re


GATE = ".github/workflows/quality-gate.yml"
AUDIT = ".github/workflows/security-audit.yml"
AUDIT_MARKERS = ("pull_request_target", "python3 -m ci.security audit")


def needed_jobs(workflow):
    block = re.search(r"^  quality-gate:\n((?:    .*\n|\s*\n)*)", workflow + "\n", re.M)
    needs = re.search(r"^    needs: \[([^\]]*)\]", block[1], re.M) if block else None
    return {job.strip() for job in needs[1].split(",")} if needs else set()


def gate_broken(read, required):
    broken = []
    if not set(required) <= needed_jobs(read(GATE) or ""):
        broken.append(GATE)
    if not all(marker in (read(AUDIT) or "") for marker in AUDIT_MARKERS):
        broken.append(AUDIT)
    return broken
