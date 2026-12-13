import test from 'node:test';
import assert from 'node:assert/strict';
import {measure} from '../scripts/market_window.mjs';

function day(n, ...jobs) {
  const updated_at = new Date(Date.UTC(2026, 11, n)).toISOString();
  return {updated_at, countries: {NL:'NL', BE:'BE', DE:'DE'},
    jobs: jobs.map(job => ({source_id:'demo', source_type:'lever', countries:['NL','BE'], internship_type:'internship',
      verification:{state:'verified', policy_version:2}, status:'open', last_verified_at:updated_at, ...job}))};
}

test('simultaneous, cumulative and lost application proof stay distinct', () => {
  const a = {id:'a'}, b = {id:'b'};
  const r = measure([day(1, {...a, application_verification:{method:'form', url:'https://example.org/a'}}),
    day(2, b), day(3, a, {...b, student_eligibility:'excluded'})]);
  assert.deepEqual(r.total, {current:1, peak:1, distinct:2, everDirect:1, direct:0,
    previouslyDirect:1, eures:0});
  assert.equal(r.countries.DE.peak, 0);
  assert.equal(r.countries.BE.distinct, 2);
  assert.equal(r.adapters.lever.everDirect, 1);
  assert.equal(r.barriers[0].count, 1);
});

test('reject duplicate IDs and invalid order, ignore stale and legacy observations', () => {
  const a = {id:'a'};
  assert.throws(() => measure([day(1,a,a)]));
  assert.throws(() => measure([day(2), day(1)]));
  assert.equal(measure([day(5, {...a,last_verified_at:day(1).updated_at},
    {id:'b',verification:{state:'verified',policy_version:1}})]).total.distinct,0);
});
