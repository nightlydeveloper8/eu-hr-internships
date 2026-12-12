// Offline staging prototype. Never write a synthetic catalog to the site.
import {readFileSync} from 'node:fs';
import {gzipSync} from 'node:zlib';
import {pathToFileURL} from 'node:url';
import {countryCounts, verifiedJob} from '../src/logic.js';

export function partition(jobs, maxBytes = 2_000_000) {
  const chunks = [], groups = new Map(), ids = new Set();
  for (const job of jobs) {
    if (!job.id || ids.has(job.id)) throw Error('Missing or duplicate ID');
    ids.add(job.id);
    // Store multi-country listings once and index the chunk for each country.
    const key = [...new Set(job.countries || [])].sort().join(',') || 'unknown';
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(job);
  }
  for (const [key, rows] of groups) {
    let bytes = 2, parts = [];
    const flush = () => chunks.push({countries:key.split(','), json:'[' + parts.join(',') + ']'});
    for (const row of rows) {
      const line = JSON.stringify(row), size = Buffer.byteLength(line);
      if (size + 2 > maxBytes) throw Error('Record exceeds chunk size');
      if (bytes + size + Number(parts.length > 0) > maxBytes) {
        flush();
        bytes = 2;
        parts = [];
      }
      bytes += size + Number(parts.length > 0);
      parts.push(line);
    }
    if (parts.length) flush();
  }
  return chunks;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const data = JSON.parse(readFileSync('data/catalog.json', 'utf8'));
  const clock = Date.parse(data.updated_at);
  const pool = data.jobs.filter(j => verifiedJob(j, clock));
  for (const n of [20000, 60000]) {
    const jobs = Array.from({length:n}, (_, i) => ({...pool[i % pool.length], id:String(i).padStart(20,'0')}));
    const start = performance.now();
    const chunks = partition(jobs);
    const ms = Math.round(performance.now() - start);
    const restored = chunks.flatMap(c => JSON.parse(c.json));
    const counts = countryCounts(jobs,clock), observed = countryCounts(restored,clock);
    if (new Set(restored.map(r => r.id)).size !== n ||
        Object.keys(counts).some(k => observed[k]?.verified !== counts[k].verified))
      throw Error('Round trip mismatch');
    const all = JSON.stringify(jobs);
    console.log({n, ms, bytes:Buffer.byteLength(all), gzip:gzipSync(all).length, chunks:chunks.length,
      largest:Math.max(...chunks.map(c => Buffer.byteLength(c.json))),
      france:chunks.filter(c => c.countries.includes('FR')).reduce((s,c) => s + Buffer.byteLength(c.json),0)});
  }
}
