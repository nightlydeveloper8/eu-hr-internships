import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
const {recoveryEvidence, upsertAlert} = createRequire(import.meta.url)('../scripts/monitor-collection.cjs');

test('Only two distinct recent healthy EURES observations resolve a single incident', async () => {
  const snapshot = day => {
    const date = '2026-12-' + day + 'T12:00:00Z';
    return {generated_at: date, sources: [{id:'public-eu-eures', checked_at:date,
      status:'ok', collected:2, recheck_coverage:{known:2,rechecked_48h:2,never_rechecked:0,
        overdue_open:0, oldest_hours:3, minimum_daily_capacity:2, estimated_daily_capacity:4}}]};
  };
  const now = Date.parse('2026-12-29T15:00Z');
  const a = snapshot(28), b = snapshot(29);
  const proof = recoveryEvidence(a,b,now);
  assert.ok(proof);
  assert.equal(recoveryEvidence(a,a,now),null);
  assert.equal(recoveryEvidence(a,b,now + 48*3600000),null);
  assert.equal(recoveryEvidence({},b,now),null);
  b.sources[0].recheck_coverage.overdue_open = 1;
  assert.equal(recoveryEvidence(a,b,now),null);
  const title = '[monitor] Collection regressions';
  const issue = {title,number:151,updated_at:'2026-12-23T12:00Z',
    body:'EURES collection failed (result count unavailable).'};
  const changes = [];
  const github = {paginate:async()=>[issue],rest:{issues:{update:async v=>changes.push(v)}}};
  const run = () => upsertAlert(github,{repo:{},runId:1},title,[],'',proof);
  await run();
  assert.equal(changes[0].state,'closed');
  issue.body += '\nLost catalog IDs: 3';
  await run();
  assert.equal(changes.length,1);
});
