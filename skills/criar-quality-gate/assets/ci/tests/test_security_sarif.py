import unittest

from ci.security.sarif import blocking, warnings


def report(severity, level="warning"):
    rule = {"id": "r1", "properties": {"security-severity": severity}} if severity else {"id": "r1"}
    result = {"ruleId": "r1", "level": level, "message": {"text": "x"},
              "locations": [{"physicalLocation": {"artifactLocation": {"uri": "a.rs"}, "region": {"startLine": 3}}}]}
    return {"runs": [{"tool": {"driver": {"rules": [rule]}}, "results": [result]}]}


class SarifTest(unittest.TestCase):
    def test_medium_or_higher_security_findings_block(self):
        self.assertEqual(blocking(report("4.0")), ["a.rs:3: r1 (4.0): x"])
        self.assertEqual(len(blocking(report("9.8"))), 1)

    def test_low_security_findings_pass(self):
        self.assertEqual(blocking(report("3.9")), [])

    def test_error_level_blocks_even_with_low_severity(self):
        self.assertEqual(len(blocking(report("2.0", "error"))), 1)

    def test_errors_without_severity_block(self):
        self.assertEqual(len(blocking(report(None, "error"))), 1)
        self.assertEqual(blocking(report(None, "note")), [])

    def test_empty_report_passes(self):
        self.assertEqual(blocking({"runs": []}), [])

    def test_rules_grouped_in_extensions_are_read(self):
        grouped = report("9.8")
        tool = grouped["runs"][0]["tool"]
        tool["extensions"] = [{"rules": tool["driver"].pop("rules")}]
        self.assertEqual(len(blocking(grouped)), 1)

    def test_level_falls_back_to_the_rule(self):
        self.assertEqual(len(blocking(semgrep("error", "HIGH"))), 1)


def semgrep(level, confidence, **extra):
    rule = {"id": "r1", "defaultConfiguration": {"level": level},
            "properties": {"tags": [f"{confidence} CONFIDENCE", "security"]}}
    return {"runs": [{"tool": {"driver": {"rules": [rule]}}, "results": [{"ruleId": "r1", **extra}]}]}


class SemgrepTest(unittest.TestCase):
    def test_confident_findings_block(self):
        for level, confidence in [("error", "HIGH"), ("error", "MEDIUM"), ("warning", "HIGH")]:
            self.assertEqual(len(blocking(semgrep(level, confidence))), 1, (level, confidence))

    def test_uncertain_findings_only_warn(self):
        for level, confidence in [("error", "LOW"), ("warning", "MEDIUM"), ("note", "HIGH")]:
            found = semgrep(level, confidence)
            self.assertEqual(blocking(found), [], (level, confidence))
            self.assertEqual(len(warnings(found)), 1, (level, confidence))

    def test_suppressed_findings_pass(self):
        found = semgrep("error", "HIGH", suppressions=[{"kind": "inSource"}])
        self.assertEqual(blocking(found), [])
