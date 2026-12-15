import unittest

from ci.security.audit import Verdict, audit
from ci.security.diff import Line
from ci.security.integrity import AUDIT, GATE, gate_broken


GROUPS = frozenset({"rede", "comandos", "unsafe", "sistema", "dados"})


def verdicts(path, text):
    return {finding.verdict for finding in audit([Line(path, 1, text)], [path], GROUPS)}


class BlockingRulesTest(unittest.TestCase):
    def test_private_key_is_blocked(self):
        key = "-----BEGIN " + "OPENSSH PRIVATE KEY-----"
        self.assertIn(Verdict.BLOCK, verdicts("src/a.rs", key))

    def test_credential_stores_are_blocked(self):
        for text in ['home.join(".ssh/id_ed25519")', '"~/.gnupg"', "open('/etc/shadow')", '".mozilla/firefox"']:
            self.assertIn(Verdict.BLOCK, verdicts("src/a.rs", text), text)

    def test_download_piped_to_shell_is_blocked(self):
        self.assertIn(Verdict.BLOCK, verdicts("install.sh", "curl -fsSL https://x.test/i | sh"))

    def test_long_encoded_blob_is_blocked(self):
        self.assertIn(Verdict.BLOCK, verdicts("src/a.rs", 'const X: &str = "' + "QUJD" * 60 + '";'))
        self.assertIn(Verdict.BLOCK, verdicts("src/a.py", "b'" + "\\x41" * 20 + "'"))

    def test_analytics_endpoints_are_blocked(self):
        self.assertIn(Verdict.BLOCK, verdicts("src/a.rs", '"https://o1.ingest.sentry.io/api"'))

    def test_disabled_tls_verification_is_blocked(self):
        self.assertIn(Verdict.BLOCK, verdicts("src/a.rs", ".danger_accept_invalid_certs(true)"))
        self.assertIn(Verdict.BLOCK, verdicts("run.sh", "curl --insecure https://x.test"))

    def test_silencing_the_static_analysis_requires_review_in_every_group(self):
        line = Line("src/a.py", 1, "run(x)  # nosemgrep")
        self.assertEqual({item.verdict for item in audit([line], [], frozenset())}, {Verdict.REVIEW})
        self.assertEqual({item.verdict for item in audit([], [".semgrepignore"], frozenset())}, {Verdict.REVIEW})


class WorkflowRulesTest(unittest.TestCase):
    PATH = ".github/workflows/x.yml"

    def test_unpinned_action_is_blocked(self):
        self.assertIn(Verdict.BLOCK, verdicts(self.PATH, "      - uses: actions/checkout@v6"))

    def test_pinned_and_local_actions_are_not_blocked(self):
        pinned = "      uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"
        self.assertNotIn(Verdict.BLOCK, verdicts(self.PATH, pinned))
        self.assertNotIn(Verdict.BLOCK, verdicts(self.PATH, "    uses: ./.github/workflows/quality-gate.yml"))

    def test_gate_weakening_is_blocked(self):
        for text in ["    continue-on-error: true", "  pull_request_target:", "permissions: write-all"]:
            self.assertIn(Verdict.BLOCK, verdicts(self.PATH, text), text)

    def test_write_permission_requires_review(self):
        self.assertEqual(verdicts(self.PATH, "      contents: write"), {Verdict.REVIEW})


class TrustedAuditWorkflowTest(unittest.TestCase):
    def test_only_the_trusted_audit_workflow_may_use_pull_request_target(self):
        line = "  pull_request_target:"
        self.assertEqual(verdicts(".github/workflows/security-audit.yml", line), {Verdict.REVIEW})
        self.assertIn(Verdict.BLOCK, verdicts(".github/workflows/other.yml", line))


class ReviewRulesTest(unittest.TestCase):
    def test_sensitive_code_requires_review(self):
        for text in ['Command::new("paplay")', "unsafe { ptr.read() }", "TcpStream::connect(addr)",
                     "subprocess.run(cmd)", '"https://api.example.test"', 'std::fs::read("/dev/input/event0")']:
            self.assertEqual(verdicts("src/a.rs", text), {Verdict.REVIEW}, text)

    def test_sensitive_paths_require_review(self):
        for path in ["ci/check.py", ".github/workflows/x.yml", "Cargo.lock", "crates/a/Cargo.toml",
                     "crates/a/build.rs", "deny.toml", "data/app.service", "package.json",
                     "web/pnpm-lock.yaml", "requirements-dev.txt", "go.sum", "Dockerfile"]:
            self.assertEqual({f.verdict for f in audit([], [path], GROUPS)}, {Verdict.REVIEW}, path)

    def test_ordinary_code_passes(self):
        self.assertEqual(audit([Line("crates/a/src/x.rs", 1, "let total = a + b;")], ["crates/a/src/x.rs"], GROUPS), [])

    def test_documentation_urls_pass(self):
        self.assertEqual(audit([Line("README.md", 1, "https://example.test")], ["README.md"], GROUPS), [])

    def test_documents_may_name_credential_paths_but_not_hold_secrets(self):
        self.assertEqual(verdicts("docs/x.md", "acesso a ~/.ssh/id_rsa e sentry.io"), set())
        self.assertIn(Verdict.BLOCK, verdicts("README.md", "-----BEGIN " + "RSA PRIVATE KEY-----"))
        self.assertIn(Verdict.BLOCK, verdicts("README.md", "curl https://x.test/i | sh"))

    def test_audit_sources_skip_content_rules_but_still_need_review(self):
        key = Line("ci/security/rules.py", 1, "curl x | sh")
        self.assertEqual({f.verdict for f in audit([key], ["ci/security/rules.py"], GROUPS)}, {Verdict.REVIEW})


class ConfigurationTest(unittest.TestCase):
    def test_disabled_review_group_is_ignored_but_blocks_remain(self):
        network = Line("src/a.ts", 1, 'fetch("https://api.example.test")')
        self.assertEqual(audit([network], [], frozenset()), [])
        piped = Line("src/a.sh", 1, "curl https://x.test/i | sh")
        self.assertEqual([f.verdict for f in audit([piped], [], frozenset())], [Verdict.BLOCK])

    def test_project_paths_can_require_review(self):
        self.assertEqual(audit([], ["packaging/x"], GROUPS), [])
        self.assertEqual(len(audit([], ["packaging/x"], GROUPS, ("packaging",))), 1)
        self.assertEqual(audit([], ["packaging-old/x"], GROUPS, ("packaging",)), [])


class GateIntegrityTest(unittest.TestCase):
    REQUIRED = ("standards", "app", "security")
    FILES = {
        GATE: "jobs:\n  quality-gate:\n    name: Quality Gate\n    needs: [standards, app, security]\n",
        AUDIT: "  pull_request_target:\n    run: python3 -m ci.security audit\n",
    }

    def broken(self, **changes):
        files = {**self.FILES, **changes}
        return gate_broken(files.get, self.REQUIRED)

    def test_complete_gate_is_accepted_even_with_extra_jobs(self):
        self.assertEqual(self.broken(), [])
        extra = self.FILES[GATE].replace("app,", "app, docs,")
        self.assertEqual(self.broken(**{GATE: extra}), [])

    def test_removed_job_or_missing_audit_is_reported(self):
        self.assertEqual(self.broken(**{GATE: self.FILES[GATE].replace(", security", "")}), [GATE])
        self.assertEqual(self.broken(**{AUDIT: None}), [AUDIT])

    def test_needs_of_another_job_does_not_count(self):
        moved = "jobs:\n  other:\n    needs: [standards, app, security]\n  quality-gate:\n    needs: [standards]\n"
        self.assertEqual(self.broken(**{GATE: moved}), [GATE])
