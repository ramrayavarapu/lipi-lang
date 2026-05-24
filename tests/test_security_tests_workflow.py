import re
import unittest
from pathlib import Path


WORKFLOW_PATH = Path(__file__).resolve().parents[1] / '.github' / 'workflows' / 'security-tests.yml'
BANDIT_TARGET_PATH = r'src/lipi\.py'
BANDIT_STEP_NAME = 'Check for Python security issues with bandit'
TRUFFLEHOG_STEP_NAME = 'Scan for secrets and credentials'


class TestSecurityTestsWorkflow(unittest.TestCase):
    def setUp(self):
        self.workflow = WORKFLOW_PATH.read_text(encoding='utf-8')

    def test_bandit_uses_medium_severity_threshold_and_fails(self):
        self.assertRegex(self.workflow, rf'bandit -r {BANDIT_TARGET_PATH} -f txt -ll')
        self.assertNotRegex(self.workflow, rf'bandit -r {BANDIT_TARGET_PATH} -f txt\s*(?:\|\||;)\s*true')
        match = re.search(
            rf'- name: {BANDIT_STEP_NAME}\n(?P<block>(?:\s{{6,}}.*\n)+)',
            self.workflow,
        )
        self.assertIsNotNone(match)
        bandit_block = match.group('block')
        self.assertNotIn('continue-on-error: true', bandit_block)

    def test_malicious_code_scan_uses_full_checkout_for_trufflehog(self):
        match = re.search(
            r'malicious-code-scan:\n(?:\s{4,}.*\n)*?\s{4}- name: Checkout code\n(?P<block>(?:\s{6,}.*\n)+)',
            self.workflow,
        )
        self.assertIsNotNone(match)
        checkout_block = match.group('block')
        self.assertIn('fetch-depth: 0', checkout_block)

    def test_trufflehog_fails_only_on_verified_results(self):
        self.assertIn('uses: trufflesecurity/trufflehog@', self.workflow)
        self.assertIn('extra_args: --results=verified', self.workflow)
        match = re.search(
            rf'- name: {TRUFFLEHOG_STEP_NAME}\n(?P<block>(?:\s{{6,}}.*\n)+)',
            self.workflow,
        )
        self.assertIsNotNone(match)
        trufflehog_block = match.group('block')
        self.assertIn('uses: trufflesecurity/trufflehog@', trufflehog_block)
        self.assertIn('extra_args: --results=verified', trufflehog_block)
        self.assertNotIn('continue-on-error: true', trufflehog_block)


if __name__ == '__main__':
    unittest.main(verbosity=2)
