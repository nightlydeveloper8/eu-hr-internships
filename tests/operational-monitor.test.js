import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

test('Hourly watchdog serializes its runs and limits permissions', () => {
  const workflow = readFileSync('.github/workflows/monitor-operational.yml', 'utf8');
  assert.match(workflow, /cron: '37 \* \* \* \*'/);
  assert.match(workflow, /group: operational-monitor/);
  assert.match(workflow, /issues: write/);
  assert.match(workflow, /actions: write/);
  assert.doesNotMatch(workflow, /contents: write/);
});
