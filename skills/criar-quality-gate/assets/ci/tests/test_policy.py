from types import SimpleNamespace
import unittest

from ci.policy import is_source, missing_checks, size_problem


CHECKS = ("Escopo", "Testes", "Segurança")
CONFIG = SimpleNamespace(vendored=("third_party",), extensions={".py"}, names={"PKGBUILD"})


def checks(body):
    return missing_checks(body, CHECKS)


class SizePolicyTest(unittest.TestCase):
    def test_new_source_respects_the_limit(self):
        self.assertIsNone(size_problem("new.py", None, "x\n" * 200, 200))
        self.assertIsNotNone(size_problem("new.py", None, "x\n" * 201, 200))

    def test_old_large_file_can_shrink_but_cannot_grow(self):
        original = "x\n" * 260
        self.assertIsNone(size_problem("old.py", original, "x\n" * 259, 200))
        self.assertIsNone(size_problem("old.py", original, original, 200))
        self.assertIsNotNone(size_problem("old.py", original, "x\n" * 261, 200))

    def test_only_project_source_is_measured(self):
        self.assertTrue(is_source("src/a.py", CONFIG))
        self.assertTrue(is_source("packaging/PKGBUILD", CONFIG))
        self.assertFalse(is_source("README.md", CONFIG))
        self.assertFalse(is_source("third_party/a.py", CONFIG))
        self.assertTrue(is_source("src/third_party.py", CONFIG))


class PullRequestPolicyTest(unittest.TestCase):
    def test_empty_or_unchecked_description_fails(self):
        self.assertEqual(checks(""), list(CHECKS))
        unchecked = "\n".join(f"- [ ] {label}: conferido" for label in CHECKS)
        self.assertEqual(checks(unchecked), list(CHECKS))

    def test_all_acknowledgements_are_required(self):
        checked = "\n".join(f"- [X] {label}: conferido" for label in CHECKS)
        self.assertEqual(checks(checked), [])
        self.assertEqual(checks(checked.replace("[X]", "[ ]", 1)), [CHECKS[0]])

    def test_checked_text_inside_code_is_not_an_acknowledgement(self):
        checked = "\n".join(f"- [x] {label}: conferido" for label in CHECKS)
        self.assertEqual(checks(f"```markdown\n{checked}\n```"), list(CHECKS))

    def test_hidden_or_indented_examples_do_not_complete_the_checklist(self):
        checked = "\n".join(f"- [x] {label}: conferido" for label in CHECKS)
        self.assertEqual(checks(f"<!--\n{checked}\n-->"), list(CHECKS))
        indented = "\n".join(f"    {line}" for line in checked.splitlines())
        self.assertEqual(checks(indented), list(CHECKS))
