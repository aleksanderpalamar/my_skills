import sys
import unittest

from ci.format import failures, selected


class FormatTest(unittest.TestCase):
    RULE = {"job": "app", "extensoes": [".py"], "diretorio": "web", "comando": ["fmt"]}

    def test_selects_changed_files_inside_the_project_folder(self):
        paths = ["web/a.py", "web/b.md", "api/c.py", "web/vendor/d.py", "website/e.py"]
        self.assertEqual(selected(paths, self.RULE, ("web/vendor",)), ["./a.py"])

    def test_leading_dash_is_not_an_option(self):
        rule = {"job": "app", "extensoes": [".py"], "comando": ["fmt"]}
        self.assertEqual(selected(["-x.py"], rule, ()), ["./-x.py"])

    def test_reports_only_failing_commands(self):
        def rule(code):
            return {"job": "app", "extensoes": [".py"], "comando": [sys.executable, "-c", f"raise SystemExit({code})"]}
        self.assertEqual(failures(["a.py"], [rule(0)], ()), [])
        self.assertEqual(len(failures(["a.py"], [rule(1)], ())), 1)
        self.assertEqual(failures(["a.md"], [rule(1)], ()), [])
