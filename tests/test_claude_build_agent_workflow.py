import unittest
from pathlib import Path


WORKFLOW_PATH = Path(__file__).resolve().parents[1] / '.github' / 'workflows' / 'claude-build-agent.yml'
DESIGN_BODY_LIMIT = 4000
TRUNCATED_TAG = '\n\n[truncated]'
CLAUDE_CODE_ACTION_SHA = 'de8e0b9c42c6cb58e904c857f164aa072244c1ac'
assert len(CLAUDE_CODE_ACTION_SHA) == 40 and all(c in '0123456789abcdef' for c in CLAUDE_CODE_ACTION_SHA), (
    'CLAUDE_CODE_ACTION_SHA must be a full 40-char lowercase git commit SHA'
)


class TestClaudeBuildAgentWorkflow(unittest.TestCase):
    def setUp(self):
        self.workflow = WORKFLOW_PATH.read_text(encoding='utf-8')

    def test_design_issue_body_is_capped_before_prompt(self):
        self.assertIn('Prepare bounded design issue body', self.workflow)
        self.assertIn('LIMIT = 4000', self.workflow)
        self.assertIn('TRUNCATED_TAG = "\\n\\n[truncated]"', self.workflow)
        self.assertIn('bounded_body = body if len(body) <= LIMIT else f"{body[:LIMIT]}{TRUNCATED_TAG}"', self.workflow)
        self.assertIn('import json, os, uuid', self.workflow)
        self.assertIn('delimiter = f"__DESIGN_ISSUE_BODY_EOF_{uuid.uuid4().hex}__"', self.workflow)
        self.assertIn('while delimiter in bounded_body:', self.workflow)

    def test_truncation_output_format(self):
        over_limit_body = 'x' * (DESIGN_BODY_LIMIT + 10)
        bounded_body = (
            over_limit_body
            if len(over_limit_body) <= DESIGN_BODY_LIMIT
            else f"{over_limit_body[:DESIGN_BODY_LIMIT]}{TRUNCATED_TAG}"
        )

        self.assertEqual(DESIGN_BODY_LIMIT + len(TRUNCATED_TAG), len(bounded_body))
        self.assertTrue(bounded_body.endswith(TRUNCATED_TAG))

    def test_uses_bounded_design_body_in_claude_prompt(self):
        self.assertIn('--- DESIGN ---', self.workflow)
        self.assertIn('--- END DESIGN ---', self.workflow)
        design_block = self.workflow.split('--- DESIGN ---', 1)[1].split('--- END DESIGN ---', 1)[0]
        self.assertIn('${{ env.DESIGN_ISSUE_BODY }}', design_block)
        self.assertNotIn('${{ github.event.issue.body }}', design_block)
        self.assertIn('env_file.write(f"DESIGN_ISSUE_BODY<<{delimiter}\\n")', self.workflow)
        self.assertIn('env_file.write(f"\\n{delimiter}\\n")', self.workflow)

    def test_runs_agentic_governance_snapshot_before_claude_execution(self):
        self.assertIn('Run agentic governance snapshot', self.workflow)
        self.assertIn('python3 src/agentic_integration.py \\', self.workflow)
        self.assertIn('--ci \\', self.workflow)
        self.assertIn('--developer-id "claude-build-agent-workflow" \\', self.workflow)
        self.assertIn('--request-file /tmp/agentic_ci_request.json \\', self.workflow)
        self.assertIn('--output /tmp/agentic_ci_result.json', self.workflow)

    def test_claude_action_is_pinned_to_commit_sha(self):
        self.assertRegex(
            self.workflow,
            r'uses: anthropics/claude-code-action@[0-9a-f]{40}',
            'anthropics/claude-code-action must be pinned to a full commit SHA',
        )
        self.assertNotRegex(
            self.workflow,
            r'uses:\s*anthropics/claude-code-action@(?![0-9a-f]{40}\b)\S+',
            'anthropics/claude-code-action must not use mutable refs like tags or branches',
        )


if __name__ == '__main__':
    unittest.main(verbosity=2)
