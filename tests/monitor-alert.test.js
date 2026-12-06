// Exercise the actual GitHub Actions github-script bodies against in-memory Issues.
// Never contacts GitHub APIs, changes the production catalog, or triggers collection.
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';
import {dirname, resolve} from 'node:path';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const nodeRequire = createRequire(import.meta.url);
const AsyncFunction = Object.getPrototypeOf(async function(){}).constructor;
const alertTitle = '[monitor] Zero currently verified HR internships';
const sources = [
  '.github/workflows/stale.yml',
  '.github/workflows/collect.yml'
];

function workflowScript(path) {
  const source = readFileSync(resolve(root, path), 'utf8');
  const marker = '          script: |';
  const start = source.lastIndexOf(marker);
  assert.ok(start >= 0, 'Missing github-script step: ' + path);
  const lines = source.slice(start + marker.length).split(/\r?\n/);
  const result = [];
  for (const line of lines) {
    if (line.trim() && !line.startsWith('            ')) break;
    result.push(line.startsWith('            ') ? line.slice(12) : '');
  }
  const script = result.join('\n');
  assert.match(script, /Zero currently verified HR internships/);
  return script;
}

function catalog(jobs) {
  return {updated_at: new Date().toISOString(), jobs};
}

function fixtureRecords() {
  const now = Date.now();
  const verified = (id, type = 'internship') => ({
    id, status: 'open', internship_type: type,
    verification: {state: 'verified', policy_version: 2},
    last_verified_at: new Date(now - 60_000).toISOString()
  });
  return {
    fresh: verified('fresh'),
    working: verified('working', 'working-student'),
    expired: {
      ...verified('expired'),
      last_verified_at: new Date(now - 49 * 60 * 60_000).toISOString()
    },
    wrongPolicy: {
      ...verified('old-policy'),
      verification: {state: 'verified', policy_version: 1}
    },
    closed: {...verified('closed'), status: 'closed'},
    unverified: {...verified('pending'), status: 'unverified'}
  };
}

function harness(path) {
  const script = workflowScript(path);
  // Executes the unmodified workflow script, including the real ES-module import.
  const execute = new AsyncFunction('require', 'github', 'context', 'core', 'process', script);
  let issues = [];
  let nextNumber = 1000;
  let currentCatalog = catalog([]);
  const calls = [];
  const issuesApi = {
    listForRepo: async ({state, creator}) => {
      assert.equal(state, 'open');
      assert.equal(creator, 'github-actions[bot]');
      return {data: issues.filter(i => i.state === 'open' && i.user.login === creator)};
    },
    create: async ({title, body}) => {
      const issue = {
        number: nextNumber++, title, body, state: 'open',
        user: {login: 'github-actions[bot]'}
      };
      issues.push(issue);
      calls.push({action: 'create', title, number: issue.number});
      return {data: issue};
    },
    update: async ({issue_number, body, state}) => {
      const issue = issues.find(i => i.number === issue_number);
      assert.ok(issue, 'Cannot update nonexistent Issue');
      if (body !== undefined) issue.body = body;
      if (state !== undefined) issue.state = state;
      calls.push({
        action: state === 'closed' ? 'close' : 'update',
        title: issue.title, number: issue.number
      });
      return {data: issue};
    }
  };
  const github = {rest: {issues: issuesApi}, paginate: async (method, params) => (await method(params)).data};
  const context = {repo: {owner: 'nightlydeveloper8', repo: 'eu-hr-internships'}, runId: 1234};
  const core = {summary: {
    addHeading() {return this;},
    addRaw() {return this;},
    write() {return Promise.resolve();}
  }};
  const requireMock = spec => {
    if (spec === 'path') return {...nodeRequire(spec), resolve: (...parts) => resolve(root, ...parts)};
    if (spec.startsWith('./scripts/')) return nodeRequire(resolve(root, spec));
    if (spec !== 'fs') return nodeRequire(spec);
    return {readFileSync: file => {
      if (file === 'data/catalog.json') return JSON.stringify(currentCatalog);
      if (file === 'data/employer-collection.json') return JSON.stringify({summary: {}});
      throw Error('Unexpected file read: ' + file);
    }};
  };
  return {
    async run(nextCatalog, title = alertTitle) {
      currentCatalog = nextCatalog;
      const from = calls.length;
      await execute(requireMock, github, context, core, {env: {JOB_STATUS: 'success'}});
      return calls.slice(from).filter(x => x.title === title);
    },
    alerts() {return issues.filter(x => x.title === alertTitle);},
    openAlerts() {return issues.filter(x => x.title === alertTitle && x.state === 'open');}
  };
}

for (const path of sources) {
  test('Alert lifecycle is idempotent in ' + path, async () => {
    const h = harness(path);
    const rows = fixtureRecords();
    // All these records must be excluded from verified HR internships.
    const zero = catalog([
      rows.working, rows.expired, rows.wrongPolicy, rows.closed, rows.unverified
    ]);
    const created = await h.run(zero);
    assert.deepEqual(created.map(x => x.action), ['create']);
    assert.match(h.openAlerts()[0].body, /Verified HR internships: 0/);
    assert.equal(h.openAlerts().length, 1);

    const repeated = await h.run(zero);
    assert.deepEqual(repeated.map(x => x.action), ['update']);
    assert.equal(repeated[0].number, created[0].number);
    assert.equal(h.alerts().length, 1);

    const recovered = catalog([...zero.jobs, rows.fresh]);
    const closed = await h.run(recovered);
    assert.deepEqual(closed.map(x => x.action), ['close']);
    assert.equal(closed[0].number, created[0].number);
    assert.equal(h.openAlerts().length, 0);

    const stable = await h.run(recovered);
    assert.deepEqual(stable, []);
    assert.equal(h.openAlerts().length, 0);

    // A new outage after recovery must be reported again, never hidden.
    const relapse = await h.run(zero);
    assert.deepEqual(relapse.map(x => x.action), ['create']);
    assert.equal(h.openAlerts().length, 1);
    assert.equal(h.alerts().length, 2); // Historical closed issue retained.
  });
}

const {freshnessLine, collectionLines, euresCoverage, upsertAlert} = nodeRequire('../scripts/monitor-collection.cjs');
const cycleStart = '2026-11-21T08:00:00Z';
const cycleEnd = '2026-11-22T08:00:00Z';
const previousCoverage = {generated_at: cycleStart, sources: []};
const currentCoverage = {generated_at: cycleEnd, sources: []};
const openCatalog = {jobs: Array.from({length: 20}, (_, id) =>
  ({id, status: 'open', internship_type: 'internship'}))};
const compare = (after = openCatalog, previous = [], current = []) => collectionLines(
  openCatalog, after, {...previousCoverage, sources: previous}, {...currentCoverage, sources: current}
);

test('Freshness alerts strictly after 36 hours', () => {
  const cutoff = Date.parse(cycleStart) + 36 * 60 * 60 * 1000;
  assert.equal(freshnessLine(cycleStart, cutoff), null);
  assert.match(freshnessLine(cycleStart, cutoff + 1), /limit 36/);
});

test('One missing ID alerts even when total records increase', () => {
  assert.deepEqual(compare(), []);
  const jobs = [...openCatalog.jobs.slice(1), {id: 21}, {id: 22}];
  assert.match(compare({jobs})[0], /Lost catalog IDs: 1/);
});

test('Open internship alert excludes an exact 15% drop', () => {
  const close = count => ({jobs: openCatalog.jobs.map((job, i) =>
    i < count ? {...job, status: 'unverified'} : job)});
  assert.deepEqual(compare(close(3)), []);
  assert.match(compare(close(4))[0], /20 → 16/);
});

test('EURES alerts on failure or zero postings, independently of HR matches', () => {
  const eures = {id: 'public-eu-eures', checked_at: cycleEnd, status: 'ok', matching: 0};
  assert.deepEqual(compare(openCatalog, [], [{...eures, collected: 1}]), []);
  assert.match(compare(openCatalog, [], [{...eures, collected: 0}])[0], /0 postings/);
  assert.match(compare(openCatalog, [], [{...eures, status: 'failed'}])[0], /failed/);
  const old = {...eures, checked_at: '2026-11-20T05:00:00Z', collected: 0};
  const imported = {...old, checked_at: '2026-11-21T05:00:00Z'};
  assert.match(compare(openCatalog, [old], [imported])[0], /0 postings/);
  assert.deepEqual(compare(openCatalog, [imported], [imported]), []);
});

test('Source failures alert strictly above 20% among recent successes attempted again', () => {
  const reports = Array.from({length: 5}, (_, id) => ({id, checked_at: cycleStart, status: 'ok'}));
  const previous = [
    ...reports,
    {id: 'old', checked_at: '2026-11-19T08:00:00Z', status: 'ok'},
    {id: 'already-failed', checked_at: cycleStart, status: 'failed'},
    {id: 'absent', checked_at: cycleStart, status: 'ok'}
  ];
  const current = previous.filter(row => row.id !== 'absent').map(row => ({
    ...row, checked_at: cycleEnd, status: row.id === 0 || typeof row.id === 'string' ? 'failed' : 'ok'
  }));
  assert.deepEqual(compare(openCatalog, previous, current), []);
  current[1].status = 'failed';
  assert.match(compare(openCatalog, previous, current)[0], /2\/5/);
});

test('Alert updates the existing issue and includes the run and first action', async () => {
  const issues = [];
  const github = {
    paginate: async () => issues,
    rest: {issues: {
      create: async issue => issues.push({...issue, number: 114}),
      update: async issue => {
        assert.equal(issue.issue_number, 114);
        issues[0].body = issue.body;
      }
    }}
  };
  const context = {repo: {owner: 'owner', repo: 'repo'}, runId: 123};
  await upsertAlert(github, context, 'Title', [], 'Inspect logs.');
  assert.equal(issues.length, 0);
  await upsertAlert(github, context, 'Title', ['Original'], 'Inspect logs.');
  await upsertAlert(github, context, 'Title', ['Updated'], 'Inspect logs.');
  assert.equal(issues.length, 1);
  assert.equal(issues[0].body.split('\n').length, 3);
  assert.match(issues[0].body, /Updated.*\n.*actions\/runs\/123.*\nFirst action: Inspect logs\./);
});

test('The scheduled freshness monitor creates and updates one stale issue', async () => {
  const h = harness('.github/workflows/stale.yml');
  const title = '[monitor] Catalog has missed its daily update';
  const fresh = catalog([fixtureRecords().fresh]);
  assert.deepEqual(await h.run(fresh, title), []);
  const stale = {...fresh, updated_at: new Date(Date.now() - 37 * 60 * 60 * 1000).toISOString()};
  const [created] = await h.run(stale, title);
  const [updated] = await h.run(stale, title);
  assert.equal(created.action, 'create');
  assert.equal(updated.action, 'update');
  assert.equal(created.number, updated.number);
});

test('EURES recheck coverage alerts on the 48h, 36h and throughput thresholds', () => {
  const metric = {
    known: 400, rechecked_24h: 350, rechecked_48h: 400, oldest_hours: 33,
    never_rechecked: 0, overdue_open: 0, estimated_daily_capacity: 240, minimum_daily_capacity: 240,
  };
  const coverage = overrides => ({sources: [{
    id: 'public-eu-eures', recheck_coverage: {...metric, ...overrides},
  }]});
  assert.deepEqual(euresCoverage(coverage()).lines, []);
  assert.match(euresCoverage(coverage()).summary, /350.*24h.*400.*48h.*33h/);
  assert.equal(euresCoverage(coverage({rechecked_48h: 390})).lines.length, 2);
  assert.equal(euresCoverage(coverage({estimated_daily_capacity: 239})).lines.length, 2);
  assert.match(euresCoverage(coverage({overdue_open: 1})).lines[1], /36h rule: 1/);
});
