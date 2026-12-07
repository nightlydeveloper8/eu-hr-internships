import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/check_pr_diary.py'
WORKFLOW = Path(__file__).resolve().parents[1] / '.github/workflows/check.yml'


class DiaryGuardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git('init', '-q')
        self.git('config', 'user.name', 'Test')
        self.git('config', 'user.email', 'test@example.test')
        self.write('docs/stato-progetto.md', '# Stato\n')
        self.git('add', '.')
        self.git('commit', '-qm', 'base')
        self.base = self.git('rev-parse', 'HEAD').strip()

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.root, text=True)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')

    def check(self, event='pull_request'):
        self.git('add', '.')
        self.git('commit', '-qm', 'change', '--allow-empty')
        head = self.git('rev-parse', 'HEAD').strip()
        env = {**os.environ, 'GITHUB_EVENT_NAME': event, 'PR_BASE_SHA': self.base, 'PR_HEAD_SHA': head}
        return subprocess.run([sys.executable, str(SCRIPT)], cwd=self.root, env=env, text=True, capture_output=True)

    def test_consolidated_diary_is_rejected(self):
        self.write('docs/stato-progetto.md', '# Changed\n')
        result = self.check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('docs/diario/<branch>.md', result.stderr)

    def test_valid_fragment_passes(self):
        self.write('docs/diario/fix/valid.md', '## 7 dicembre 2026 — Titolo\n' + 'test\n' * 7)
        self.assertEqual(self.check().returncode, 0)

    def test_nine_lines_are_rejected(self):
        self.write('docs/diario/fix/long.md', '## 7 dicembre 2026 — Titolo\n' + 'test\n' * 8)
        result = self.check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('9', result.stderr)

    def test_invalid_header_is_rejected(self):
        self.write('docs/diario/fix/bad.md', '## senza data — Titolo\n')
        self.assertNotEqual(self.check().returncode, 0)

    def test_push_is_skipped_and_workflow_gates_job(self):
        self.write('docs/stato-progetto.md', '# Changed\n')
        result = self.check('push')
        self.assertEqual(result.returncode, 0)
        self.assertIn('saltato', result.stdout)
        self.assertIn("if: github.event_name == 'pull_request'", WORKFLOW.read_text())


if __name__ == '__main__':
    unittest.main()
