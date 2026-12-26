import { chromium } from 'playwright-core';

const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
const page = await ctx.newPage();
const errors = [];
page.on('console', (m) => { if (m.type() === 'error') errors.push('console: ' + m.text()); });
page.on('pageerror', (e) => errors.push('pageerror: ' + e.message));

/* ---------------- MPP verdict lab ---------------- */
await page.goto('http://127.0.0.1:4173/mcp-provenance-protocol/', { waitUntil: 'networkidle' });
const dag = async () => page.evaluate(() => {
  const q = (s) => document.querySelector(s);
  const badges = {};
  document.querySelectorAll('[data-dag-badge]').forEach((el) => {
    badges[el.dataset.dagBadge] = el.textContent.trim() + ':' + el.className.replace('verdict__badge ', '');
  });
  const cls = (sel) => [...document.querySelectorAll(sel)].filter((el) => el.getAttribute('class').split(' ').length > 1)
    .map((el) => (el.dataset.node || el.dataset.edge) + '=' + el.getAttribute('class').split(' ').slice(1).join('+')).join(',');
  return {
    pill: q('[data-dag-pill]').textContent.trim(),
    tone: q('[data-dag-pill]').dataset.tone,
    pressed: [...document.querySelectorAll('[data-dag][aria-pressed="true"]')].map((x) => x.dataset.dag).join(','),
    nodes: cls('.n-node'),
    edges: cls('.edge'),
    jira: q('[data-text="jiraTitle"]').textContent + ' / ' + q('[data-text="jiraSub"]').textContent,
    reportSub: q('[data-text="reportSub"]').textContent,
    keyText: q('[data-text="keyText"]').textContent,
    title: q('[data-dag-title]').textContent.slice(0, 34),
    desc: Object.fromEntries([...document.querySelectorAll('[data-dag-desc]')].map((el) => [el.dataset.dagDesc, el.textContent])),
    badges
  };
});
const dagExpected = {
  intact: { pill: 'intact · T1 verified', tone: 'ok', nodes: '', edges: '', badges: { integrity: 'pass:is-ok', authenticity: 'pass:is-ok', trust: 'tier T1:is-ok', freshness: 'pass:is-ok', completeness: '100%:is-ok', consistency: 'pass:is-ok' }, jira: 'JIRA TICKET / T0 · source' },
  tamper: { pill: 'integrity failed', tone: 'bad', nodes: 'merger=is-danger', edges: 'priority_merger=is-bad', badges: { integrity: 'FAIL:is-bad', authenticity: 'pass:is-ok', trust: 'tier T1:is-ok', freshness: 'pass:is-ok', completeness: '100%:is-ok', consistency: 'pass:is-ok' } },
  missing: { pill: 'partial · gap node', tone: 'warn', nodes: 'jira=is-gap', edges: 'jira_merger=is-gap', badges: { integrity: 'pass:is-ok', authenticity: 'pass:is-ok', trust: 'tier T1:is-ok', freshness: 'pass:is-ok', completeness: '50%:is-warn', consistency: 'pass:is-ok' }, jira: 'GAP NODE / missing parent', reportSub: 'T1 · 1 parent + gap' },
  revoked: { pill: 'trust failed · key revoked', tone: 'bad', nodes: 'merger=is-dim,report=is-dim,key=is-danger', edges: 'merger_report=is-dim', badges: { integrity: 'pass:is-ok', authenticity: 'pass:is-ok', trust: 'FAIL:is-bad', freshness: 'pass:is-ok', completeness: '100%:is-ok', consistency: 'pass:is-ok' }, keyText: 'KEY REVOKED · merger@lab' },
  conflict: { pill: 'consistency conflict', tone: 'bad', nodes: 'report=is-gap', edges: 'merger_report=is-gap', badges: { integrity: 'pass:is-ok', authenticity: 'pass:is-ok', trust: 'tier T1:is-ok', freshness: 'pass:is-ok', completeness: '100%:is-ok', consistency: 'FAIL:is-bad' }, reportSub: 'conflicting claims' }
};
for (const [name, exp] of Object.entries(dagExpected)) {
  await page.click(`[data-dag="${name}"]`);
  const r = await dag();
  const probs = [];
  for (const k of ['pill', 'tone', 'nodes', 'edges', 'jira', 'reportSub', 'keyText']) {
    if (exp[k] !== undefined && r[k] !== exp[k]) probs.push(`${k}: got "${r[k]}" want "${exp[k]}"`);
  }
  for (const [k, v] of Object.entries(exp.badges || {})) {
    if (r.badges[k] !== v) probs.push(`badge ${k}: got "${r.badges[k]}" want "${v}"`);
  }
  if (r.pressed !== name) probs.push(`pressed=${r.pressed}`);
  console.log((probs.length ? 'FAIL' : 'OK  ') + ` mpp-dag:${name} -> [${r.tone}] ${r.pill} | nodes(${r.nodes}) edges(${r.edges}) | title="${r.title}"`);
  if (probs.length) errors.push(`dag ${name}: ` + probs.join('; '));
  if (name === 'intact') {
    const r2 = await dag();
    console.log('     intact axes:', JSON.stringify(r2.desc).slice(0, 160));
  }
}

/* copy button check */
await page.click('#docs .copy-btn, .copy-btn');
await page.waitForTimeout(200);
const copyLabel = await page.evaluate(() => [...document.querySelectorAll('.copy-btn')].map((b) => b.textContent.trim()));
console.log('     copy labels after click:', copyLabel.join(' | '));

console.log(errors.length ? 'ERRORS:\n' + errors.join('\n') : 'ALL MPP INTERACTIONS OK');
await b.close();
