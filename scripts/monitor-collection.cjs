// Compare consecutive finalized cycles using the catalog's published status.
const HOUR = 60 * 60 * 1000;

function freshnessLine(updatedAt, now = Date.now()) {
  const age = (now - Date.parse(updatedAt)) / HOUR;
  if (!Number.isFinite(age)) return 'Catalog timestamp unavailable or invalid.';
  if (age > 36) return `Catalog age: ${age.toFixed(2)} hours (limit 36), updated ${updatedAt}.`;
  return null;
}

function collectionLines(before, after, previousCoverage, coverage) {
  const ids = new Set(after.jobs.map(job => job.id));
  const lost = new Set(before.jobs.filter(job => !ids.has(job.id)).map(job => job.id));
  const open = catalog => catalog.jobs.filter(job =>
    job.status === 'open' && job.internship_type === 'internship').length;
  const previousOpen = open(before);
  const currentOpen = open(after);
  const lines = [];
  if (lost.size) lines.push(`Lost catalog IDs: ${lost.size} (${before.jobs.length} → ${after.jobs.length} records).`);
  if ((previousOpen - currentOpen) * 100 > previousOpen * 15) {
    lines.push(`Open HR internships: ${previousOpen} → ${currentOpen} (drop greater than 15%).`);
  }

  // Coverage carries forward older reports for sources absent from this cycle.
  const previous = new Map(previousCoverage.sources.map(report => [report.id, report]));
  const current = coverage.sources.filter(report => {
    const checked = Date.parse(report.checked_at);
    return checked > Date.parse(previousCoverage.generated_at) &&
      checked <= Date.parse(coverage.generated_at);
  });
  const euresId = 'public-eu-eures';
  const previousEures = previous.get(euresId);
  // An independent EURES snapshot is usually older than the regular cycle.
  const eures = coverage.sources.find(report => report.id === euresId &&
    (!previousEures || Date.parse(report.checked_at) > Date.parse(previousEures.checked_at)) &&
    Date.parse(report.checked_at) <= Date.parse(coverage.generated_at));
  if (eures?.status === 'failed') lines.push('EURES collection failed (result count unavailable).');
  else if (eures?.collected === 0) lines.push('EURES returned 0 postings.');

  const eligible = current.filter(report => {
    const prior = previous.get(report.id);
    const age = Date.parse(coverage.generated_at) - Date.parse(prior?.checked_at);
    return age >= 0 && age <= 48 * HOUR &&
      (prior.status === 'ok' || (prior.status === 'partial' &&
        (prior.records_inspected > 0 || prior.explicit_empty)));
  });
  const failed = eligible.filter(report => report.status === 'failed').length;
  if (failed * 100 > eligible.length * 20) {
    lines.push(`Recently successful sources failed: ${failed}/${eligible.length} (limit 20%).`);
  }
  return lines;
}

function euresCoverage(coverage) {
  const metric = coverage.sources.find(report => report.id === 'public-eu-eures')?.recheck_coverage;
  if (!metric) return null;
  const oldest = metric.oldest_hours === null ? 'unknown' : `${metric.oldest_hours}h`;
  const summary = `EURES: ${metric.known} known, ${metric.rechecked_24h} rechecked within 24h, ${metric.rechecked_48h} within 48h, oldest ${oldest}, ${metric.never_rechecked} never rechecked. Estimated capacity ${metric.estimated_daily_capacity}/day (minimum ${metric.minimum_daily_capacity}/day).`;
  const alert = metric.rechecked_48h < metric.known || metric.overdue_open > 0 ||
    metric.estimated_daily_capacity < metric.minimum_daily_capacity;
  return {summary, lines: alert ? [summary, `Open IDs overdue by the 36h rule: ${metric.overdue_open}.`] : []};
}

// Recover only the two EURES-specific incidents. Other regressions need their own evidence.
function recoveryEvidence(previous, current, now = Date.now()) {
  const stamps = [];
  for (const coverage of [previous, current]) {
    const report = coverage?.sources?.find(r => r.id === 'public-eu-eures');
    const m = report?.recheck_coverage;
    const checked = Date.parse(report?.checked_at);
    const published = Date.parse(coverage?.generated_at);
    if (!(checked <= published && published <= now && published - checked <= 36 * HOUR) ||
        report.status !== 'ok' || !(report.collected > 0) || !m ||
        !Number.isInteger(m.known) || m.known <= 0 || m.rechecked_48h !== m.known ||
        m.never_rechecked !== 0 || m.overdue_open !== 0 ||
        !Number.isFinite(m.oldest_hours) || m.oldest_hours < 0 || m.oldest_hours > 48 ||
        !(m.minimum_daily_capacity > 0 && m.estimated_daily_capacity >= m.minimum_daily_capacity)) return null;
    stamps.push(checked);
  }
  return stamps[0] < stamps[1] && now - stamps[1] <= 36 * HOUR &&
    stamps[1] - stamps[0] <= 48 * HOUR ? stamps : null;
}

async function upsertAlert(github, context, title, lines, action, evidence = null) {
  const recovery = !lines.length;
  if (recovery && !evidence) return;
  const repo = context.repo;
  const run = `https://github.com/${repo.owner}/${repo.repo}/actions/runs/${context.runId}`;
  const body = [...lines, `[Workflow run](${run})`, `First action: ${action}`].join('\n');
  const issues = await github.paginate(github.rest.issues.listForRepo, {
    ...repo, state: 'open', creator: 'github-actions[bot]', per_page: 100
  });
  const existing = issues.find(issue => !issue.pull_request && issue.title === title);
  if (recovery) {
    if (!existing || !(Date.parse(existing.updated_at) < evidence[0])) return;
    const incident = existing.body.split('[Workflow run]')[0].trim();
    const covered = title === '[monitor] EURES recheck coverage' && incident.startsWith('EURES: ');
    const failed = title === '[monitor] Collection regressions' &&
      incident === 'EURES collection failed (result count unavailable).';
    if (!covered && !failed) return;
    await github.rest.issues.update({...repo, issue_number: existing.number, state: 'closed',
      body: existing.body + '\\n\\nRecovered in two EURES snapshots: ' +
        evidence.map(t => new Date(t).toISOString()).join(', ') + '. [Run](' + run + ')'});
    return;
  }
  if (existing) {
    await github.rest.issues.update({...repo, issue_number: existing.number, body});
  } else {
    await github.rest.issues.create({...repo, title, body});
  }
}

module.exports = {recoveryEvidence, freshnessLine, collectionLines, euresCoverage, upsertAlert};
