import unittest
from pathlib import Path


WORKFLOW_PATH = Path(__file__).resolve().parents[1] / '.github' / 'workflows' / 'build-check.yml'
COVERAGE_THRESHOLD = 70


class TestBuildCheckWorkflow(unittest.TestCase):
    def setUp(self):
        self.workflow = WORKFLOW_PATH.read_text(encoding='utf-8')

    def test_coverage_threshold_is_enforced(self):
        self.assertIn(
            f'python -m coverage report --fail-under={COVERAGE_THRESHOLD} --include="src/*"',
            self.workflow,
        )
        self.assertNotIn('|| python -m coverage report', self.workflow)
        self.assertNotIn('Warn (do not fail) if coverage is below the 70% target in system.yaml', self.workflow)
        self.assertNotIn("python3 - <<'PYEOF'", self.workflow)


if __name__ == '__main__':
    unittest.main(verbosity=2)
