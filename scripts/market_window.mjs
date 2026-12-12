// Measure observed coverage only. Historical IDs are not simultaneous vacancies.
import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {evidenceLevel} from '../src/logic.js';

function snapshot(catalog) {
  const clock = Date.parse(catalog.updated_at);
  if (!Number.isFinite(clock)) throw Error('Invalid snapshot date');
  const ids = new Set(), active = [];
  for (const job of catalog.jobs) {
    if (!job.id || ids.has(job.id)) throw Error('Missing or duplicate ID');
    ids.add(job.id);
    if (job.student_eligibility === 'excluded' || job.internship_type !== 'internship'
        || job.ownership_risk?.state === 'historical-unreviewed-external-host') continue;
    const level = evidenceLevel(job, clock);
    if (level !== 'lead') active.push({job, level});
  }
  return {clock, active, countries: Object.keys(catalog.countries)};
}

export function measure(catalogs) {
  const series = Array.from(catalogs, snapshot);
  if (!series.length || series.some((s,i) => i && s.clock <= series[i-1].clock))
    throw Error('Expected chronological snapshots');
  const latest = series.at(-1);
  function summarize(accept) {
    const samples = series.map(s => s.active.filter(({job}) => accept(job)));
    const current = samples.at(-1);
    const unique = new Set(), direct = new Set();
    for (const sample of samples) for (const {job, level} of sample) {
      unique.add(job.id);
      if (level === 'direct') direct.add(job.id);
    }
    return {current: current.length, peak: Math.max(...samples.map(s => s.length)),
      distinct: unique.size, everDirect: direct.size,
      direct: current.filter(r => r.level === 'direct').length,
      eures: current.filter(r => r.job.source_type === 'eures-search').length,
      previouslyDirect: current.filter(r => r.level !== 'direct' && direct.has(r.job.id)).length};
  }
  const all = series.flatMap(s => s.active);
  const sources = [...new Set(all.map(r => r.job.source_id))];
  const adapters = [...new Set(all.map(r => r.job.source_type))];
  const barriers = new Map();
  for (const {job, level} of latest.active) {
    if (level !== 'current') continue;
    const reason = job.verification.application_reason || 'No explicit application reason';
    const key = JSON.stringify([job.source_id, reason]);
    if (!barriers.has(key)) barriers.set(key, {source: job.source_id, reason, count: 0});
    barriers.get(key).count++;
  }
  return {from: new Date(series[0].clock), to: new Date(latest.clock), samples: series.length,
    total: summarize(() => true),
    countries: Object.fromEntries(latest.countries.map(c => [c, summarize(j => j.countries.includes(c))])),
    adapters: Object.fromEntries(adapters.map(type => [type, summarize(j => j.source_type === type)])),
    sources: Object.fromEntries(sources.map(id => [id, summarize(j => j.source_id === id)])),
    barriers: [...barriers.values()].sort((a,b) => b.count-a.count)};
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  function* read() {
    for (const path of process.argv.slice(2)) yield JSON.parse(readFileSync(path, 'utf8'));
  }
  console.log(JSON.stringify(measure(read()), null, 2));
}
