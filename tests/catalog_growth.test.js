import test from 'node:test';
import assert from 'node:assert/strict';
import {growth} from '../scripts/catalog_growth.mjs';

const stamp = '2026-12-01T00:00:00Z';
const active = {id:'a', countries:['IT','FR'], source_id:'one', status:'open',
  verification:{state:'verified', policy_version:2}, last_verified_at:stamp};
const catalog = jobs => ({updated_at:stamp, jobs, countries:{IT:'Italy', FR:'France'}});

test('growth separates fresh IDs, returning records, source transfers and expired evidence', () => {
  const before = catalog([active, {...active,id:'b',status:'closed'}, {...active,id:'c'}]);
  const after = catalog([{...active,source_id:'two'}, {...active,id:'b'},
    {...active,id:'c',last_verified_at:'2026-11-25T00:00:00Z'}, {...active,id:'d'}]);
  const result = growth(before,after);
  assert.deepEqual(result.total,{before:2,after:3,net:1,newIds:1,newDirect:0,direct:0,
    returningOrMovedIn:1,noLongerCurrentOrMovedOut:1});
  assert.equal(result.lostIds,0);
  assert.equal(result.bySource.two.newIds,0);
  assert.equal(result.bySource.two.returningOrMovedIn,1);
  assert.equal(result.byCountry.IT.after,3);
  assert.equal(result.byCountry.FR.after,3);
});

test('growth surfaces lost IDs and rejects duplicate IDs or reversed clocks', () => {
  assert.equal(growth(catalog([active]),catalog([])).lostIds,1);
  assert.throws(() => growth(catalog([]),catalog([active,active])),/duplicate/);
  assert.throws(() => growth({...catalog([]),updated_at:'2026-12-02'},catalog([])),/Reversed/);
});
