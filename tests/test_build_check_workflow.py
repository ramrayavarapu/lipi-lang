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

    def test_old_inline_coverage_script_is_removed(self):
        """Verify legacy inline Python coverage script is removed."""
        self.assertNotIn("python3 - <<'PYEOF'", self.workflow)

    def test_no_silent_failure_mechanics(self):
        """Verify no structural patterns that enable silent coverage failures."""
        # Ensure there's no coverage report step that silently exits 0 on failure
        self.assertNotIn('sys.exit(0)', self.workflow)
        self.assertNotIn('coverage json', self.workflow)


if __name__ == '__main__':
    unittest.main(verbosity=2)
