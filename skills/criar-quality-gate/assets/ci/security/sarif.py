import json
from pathlib import Path
from textwrap import shorten


THRESHOLD = 4.0
MESSAGE_LIMIT = 240
CONFIDENT = {("error", "HIGH"), ("error", "MEDIUM"), ("warning", "HIGH")}


def rules(run):
    tool = run.get("tool", {})
    components = [tool.get("driver", {}), *tool.get("extensions", [])]
    return {rule.get("id"): rule for component in components for rule in component.get("rules", [])}


def rule_id(result):
    return result.get("ruleId") or result.get("rule", {}).get("id")


def level(result, rule):
    return result.get("level") or rule.get("defaultConfiguration", {}).get("level", "warning")


def confidence(rule):
    tags = rule.get("properties", {}).get("tags", [])
    return next((tag.split()[0] for tag in tags if tag.endswith(" CONFIDENCE")), None)


def location(result):
    places = result.get("locations") or [{}]
    physical = places[0].get("physicalLocation", {})
    uri = physical.get("artifactLocation", {}).get("uri", "?")
    return f"{uri}:{physical.get('region', {}).get('startLine', 0)}"


def describe(result, rule):
    severity = rule.get("properties", {}).get("security-severity")
    label = f" ({severity})" if severity else ""
    name = (rule_id(result) or "?").rsplit(".", 1)[-1]
    text = shorten(result.get("message", {}).get("text", ""), MESSAGE_LIMIT, placeholder="...")
    return f"{location(result)}: {name}{label}: {text}"


def blocks(result, rule):
    known = confidence(rule)
    if known:
        return (level(result, rule), known) in CONFIDENT
    severity = rule.get("properties", {}).get("security-severity")
    return level(result, rule) == "error" or (severity is not None and float(severity) >= THRESHOLD)


def findings(report):
    for run in report.get("runs", []):
        known = rules(run)
        for result in run.get("results", []):
            if not result.get("suppressions"):
                yield result, known.get(rule_id(result), {})


def blocking(report):
    return [describe(result, rule) for result, rule in findings(report) if blocks(result, rule)]


def warnings(report):
    return [describe(result, rule) for result, rule in findings(report) if not blocks(result, rule)]


def reports(directory):
    return [json.loads(path.read_text()) for path in sorted(Path(directory).glob("*.sarif"))]
