import unittest
from pathlib import Path


WORKFLOW_PATH = Path(__file__).resolve().parents[1] / '.github' / 'workflows' / 'build-check.yml'


class TestBuildCheckWorkflow(unittest.TestCase):
    def setUp(self):
        self.workflow = WORKFLOW_PATH.read_text(encoding='utf-8')

    def test_coverage_report_uses_fail_under_threshold(self):
        """Verify coverage command enforces 70% threshold with --fail-under flag."""
        self.assertIn(
            'python -m coverage report --fail-under=70 --include="src/*"',
            self.workflow,
        )

    def test_coverage_report_does_not_have_silent_fallback(self):
        """Verify no fallback coverage report that silently succeeds."""
        self.assertNotIn('|| python -m coverage report', self.workflow)

    def test_no_silent_failure_mechanics(self):
        """Verify no structural patterns that enable silent coverage failures."""
        self.assertNotIn('sys.exit(0)', self.workflow)
        self.assertNotIn('coverage json', self.workflow)

    def test_runs_agentic_governance_snapshot(self):
        self.assertIn('Run agentic governance snapshot', self.workflow)
        self.assertIn('continue-on-error: true', self.workflow)
        self.assertIn('python3 src/agentic_integration.py \\', self.workflow)
        self.assertIn('--ci \\', self.workflow)
        self.assertIn('--developer-id "build-check-workflow" \\', self.workflow)
        self.assertIn('--request-file /tmp/agentic_ci_request.json \\', self.workflow)
        self.assertIn('--output /tmp/agentic_ci_result.json', self.workflow)


if __name__ == '__main__':
    unittest.main(verbosity=2)
