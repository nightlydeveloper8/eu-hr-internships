"""Offline counterfactual using the published catalog and last source reports.

This simple six-worker-per-shard model does not model retries, installation,
network contention or real executor ordering; it is not a workflow duration.
"""
import heapq
import json
from datetime import datetime, timedelta
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from collector.daily import rotation_due, source_shard, shared_collection_hosts, split_collection_sources
from collector.pipeline import finalize


def main():
    def read(name):
        return json.loads((ROOT / 'data' / (name + '.json')).read_text())
    registry, catalog, coverage = read('sources'), read('catalog'), read('coverage')
    regular, _ = split_collection_sources(registry)
    shared = shared_collection_hosts(regular)
    previous = {r['id']: r for r in coverage['sources']}
    rotated = set(read('universal-rotation')['source_ids'])
    stamp = catalog['last_attempt_at']
    start = datetime.fromisoformat(stamp)
    def duration(selected):
        lanes = [[0.0] * 6 for _ in range(16)]
        for source in selected:
            lane = lanes[source_shard(source, 16, shared)]
            at = heapq.heappop(lane)
            heapq.heappush(lane, at + previous.get(source['id'], {}).get('duration_seconds', 0))
        return round(max(max(lane) for lane in lanes), 1)
    baseline_gets = sum(previous.get(s['id'], {}).get('requests', 0) for s in regular)
    days = []
    for offset in range(7):
        date = (start + timedelta(days=offset)).isoformat()
        selected = [s for s in regular if rotation_due(s, date, rotated, catalog['jobs'], previous)]
        selected_ids = {s['id'] for s in selected}
        skipped = [s for s in regular if s['id'] not in selected_ids]
        days.append(dict(day=date[:10], skipped=len(skipped),
                         gets=baseline_gets-sum(previous.get(s['id'], {}).get('requests', 0) for s in skipped),
                         model_seconds=duration(selected)))
    skipped_ids = {s['id'] for s in regular if not rotation_due(s, stamp, rotated, catalog['jobs'], previous)}
    parts = [dict(report=dict(id=s['id'], status='failed', checked_at=stamp), jobs=[], closure_eligible=[]) for s in regular]
    with tempfile.TemporaryDirectory() as tmp:
        before, _ = finalize(registry, regular, catalog, coverage, parts, stamp, Path(tmp))
        after, _ = finalize(registry, [s for s in regular if s['id'] not in skipped_ids], catalog, coverage,
                            [p for p in parts if p['report']['id'] not in skipped_ids], stamp, Path(tmp))
    old = {j['id']: j for j in before['jobs']}
    new = {j['id']: j for j in after['jobs']}
    count_open = lambda jobs: sum(j.get('status') == 'open' and j.get('internship_type') == 'internship' for j in jobs)
    print(json.dumps(dict(baseline_gets=baseline_gets, baseline_model_seconds=duration(regular), days=days,
                          replay=dict(skipped=len(skipped_ids), ids_before=len(old), ids_after=len(new),
                                      lost_ids=len(old.keys()-new.keys()), changed_jobs=sum(old[i] != new[i] for i in old.keys() & new.keys()),
                                      open_before=count_open(old.values()), open_after=count_open(new.values()))), indent=2))


if __name__ == '__main__':
    main()
