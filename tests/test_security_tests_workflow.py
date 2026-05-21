import unittest
from pathlib import Path


WORKFLOW_PATH = Path(__file__).resolve().parents[1] / '.github' / 'workflows' / 'security-tests.yml'


class TestSecurityTestsWorkflow(unittest.TestCase):
    def setUp(self):
        self.workflow = WORKFLOW_PATH.read_text(encoding='utf-8')

    def test_bandit_uses_medium_severity_threshold_and_fails(self):
        self.assertIn('bandit -r src/lipi.py -f txt -ll', self.workflow)
        self.assertNotIn('bandit -r src/lipi.py -f txt || true', self.workflow)

    def test_trufflehog_fails_only_on_verified_results(self):
        self.assertIn('uses: trufflesecurity/trufflehog@37b77001d0174ebec2fcca2bd83ff83a6d45a3ab # v3.95.3', self.workflow)
        self.assertIn('extra_args: --results=verified --fail', self.workflow)
        trufflehog_block = self.workflow.split('- name: Scan for secrets and credentials', 1)[1].split('- name: Check for suspicious patterns', 1)[0]
        self.assertNotIn('continue-on-error: true', trufflehog_block)


if __name__ == '__main__':
    unittest.main(verbosity=2)
