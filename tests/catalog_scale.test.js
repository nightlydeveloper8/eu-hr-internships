import test from 'node:test';
import assert from 'node:assert/strict';
import {partition} from '../scripts/catalog_scale.mjs';

test('country chunks bound UTF-8 size and preserve distinct and multinational records', () => {
  const jobs = ['a','b','c'].map(id => ({id, title:'é'.repeat(20), countries:['FR','BE']}));
  jobs.push({id:'d',countries:[]});
  const chunks = partition(jobs, 100);
  assert.equal(chunks.length, 4);
  assert.ok(chunks.every(c => Buffer.byteLength(c.json) <= 100));
  assert.deepEqual(chunks.flatMap(c => JSON.parse(c.json)), jobs);
  assert.deepEqual(chunks[0].countries, ['BE','FR']);
  assert.throws(() => partition(jobs,10), /exceeds/);
  assert.throws(() => partition([...jobs,jobs[0]]), /duplicate/);
});
