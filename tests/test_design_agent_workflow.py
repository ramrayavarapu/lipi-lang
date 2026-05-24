import unittest
from pathlib import Path


WORKFLOW_PATH = Path(__file__).resolve().parents[1] / '.github' / 'workflows' / 'design-agent.yml'


class TestDesignAgentWorkflow(unittest.TestCase):
    def setUp(self):
        self.workflow = WORKFLOW_PATH.read_text(encoding='utf-8')

    def test_design_agent_uses_pinned_github_script_sha(self):
        self.assertIn(
            'uses: actions/github-script@ed597411d8f924073f98dfc5c65a23a2325f34cd # v8',
            self.workflow
        )
        self.assertNotRegex(
            self.workflow,
            r'uses:\s*actions/github-script@v\d+(?:\.\d+)*(?:[-+][0-9A-Za-z.-]+)?\b',
        )

    def test_design_agent_triggers_on_pull_request_open(self):
        self.assertIn('pull_request:', self.workflow)
        self.assertIn('types: [opened]', self.workflow)
        self.assertIn("github.event_name == 'pull_request'", self.workflow)

    def test_design_agent_posts_comment_for_pull_requests(self):
        self.assertIn("context.eventName === 'pull_request'", self.workflow)
        self.assertIn('Design Proposal comment posted to PR', self.workflow)
        self.assertIn('Source: Pull Request #${pr.number}', self.workflow)

    def test_design_agent_skips_filtered_pull_requests(self):
        self.assertIn('- name: Evaluate PR filters', self.workflow)
        self.assertIn('/^Auto-fix:/i.test(title)', self.workflow)
        self.assertIn('/\\b(close|closes|closed|fix|fixes|fixed|resolve|resolves|resolved)\\s+#(\\d+)\\b/ig', self.workflow)
        self.assertIn("labels.includes('design')", self.workflow)
        self.assertIn("core.setOutput('skip_design', 'true')", self.workflow)
        self.assertEqual(
            self.workflow.count(
                "if: github.event_name != 'pull_request' || steps.pr_filter.outputs.skip_design != 'true'"
            ),
            2,
            "Both 'Generate Design Proposal' and 'Publish Design Proposal' must have the skip guard",
        )


if __name__ == '__main__':
    unittest.main(verbosity=2)
