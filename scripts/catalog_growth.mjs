// Compare saved, already deduplicated catalogs at their own publication clocks.
import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {evidenceLevel} from '../src/logic.js';

function snapshot(data) {
  const clock = Date.parse(data.updated_at);
  if (!Number.isFinite(clock)) throw Error('Invalid catalog clock');
  const ids = new Set(), active = new Map();
  for (const job of data.jobs) {
    if (!job.id || ids.has(job.id)) throw Error('Missing or duplicate catalog ID');
    ids.add(job.id);
    const level = evidenceLevel(job, clock);
    if (level !== 'lead' && job.student_eligibility !== 'excluded' &&
        job.ownership_risk?.state !== 'historical-unreviewed-external-host') {
      active.set(job.id, {job, level});
    }
  }
  return {clock, ids, active};
}

export function growth(before, after) {
  const a = snapshot(before), b = snapshot(after);
  if (b.clock < a.clock) throw Error('Reversed snapshots');
  const summarize = accept => {
    const old = [...a.active.values()].filter(({job}) => accept(job));
    const current = [...b.active.values()].filter(({job}) => accept(job));
    const fresh = current.filter(({job}) => !a.ids.has(job.id));
    const retained = current.filter(({job}) => a.active.has(job.id) && accept(a.active.get(job.id).job));
    const direct = rows => rows.filter(row => row.level === 'direct').length;
    return {before: old.length, after: current.length, net: current.length - old.length,
      newIds: fresh.length, newDirect: direct(fresh), direct: direct(current),
      returningOrMovedIn: current.length - retained.length - fresh.length,
      noLongerCurrentOrMovedOut: old.length - retained.length};
  };
  const sources = new Set([...a.active.values(), ...b.active.values()].map(({job}) => job.source_id));
  const countries = new Set([...Object.keys(before.countries), ...Object.keys(after.countries)]);
  return {from: before.updated_at, to: after.updated_at,
    lostIds: [...a.ids].filter(id => !b.ids.has(id)).length, total: summarize(() => true),
    byCountry: Object.fromEntries([...countries].map(c => [c, summarize(j => j.countries.includes(c))])),
    bySource: Object.fromEntries([...sources].map(s => [s, summarize(j => j.source_id === s)]))};
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [previous, current = 'data/catalog.json'] = process.argv.slice(2);
  if (!previous) throw Error('Usage: node scripts/catalog_growth.mjs previous.json [current.json]');
  const read = path => JSON.parse(readFileSync(path, 'utf8'));
  console.log(JSON.stringify(growth(read(previous), read(current)), null, 2));
}
