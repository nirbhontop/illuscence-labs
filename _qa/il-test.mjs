import { chromium } from 'playwright-core';

const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
const page = await ctx.newPage();
const errors = [];
page.on('console', (m) => { if (m.type() === 'error') errors.push('console: ' + m.text()); });
page.on('pageerror', (e) => errors.push('pageerror: ' + e.message));

/* ---------------- mcp-canary detector ---------------- */
await page.goto('http://127.0.0.1:4173/mcp-canary/', { waitUntil: 'networkidle' });
const det = async () => page.evaluate(() => ({
  verdict: document.querySelector('[data-det-verdict]').textContent,
  chain: [...document.querySelectorAll('[data-det-chain] span')].map((s) => s.textContent).join(' > '),
  conf: document.querySelector('[data-det-pill]').textContent,
  path: document.querySelector('[data-det-field="path"]').textContent,
  excerpt: document.querySelector('[data-det-field="excerpt"]').textContent,
  views: document.querySelector('[data-det-field="views"]').textContent,
  state: document.querySelector('[data-det-right]').dataset.state
}));
const expected = {
  plain: ['LEAK', 'exact'],
  base64: ['LEAK', 'json-string > base64'],
  jsonescape: ['LEAK', 'json-string'],
  html: ['LEAK', 'json-string > escape-decode'],
  url: ['LEAK', 'json-string > url-decode'],
  zero: ['LEAK', 'json-string > unicode-normalize'],
  whitespace: ['LEAK', 'json-string > whitespace-strip'],
  lower: ['NO MATCH', ''],
  reversed: ['NO MATCH', ''],
  paraphrased: ['NO MATCH', '']
};
for (const [name, [verdict, chain]] of Object.entries(expected)) {
  await page.click(`[data-det-preset="${name}"]`);
  const r = await det();
  const ok = r.verdict === verdict && (chain === '' || r.chain === chain);
  console.log((ok ? 'OK  ' : 'FAIL') + ` canary:${name} -> ${r.verdict} | ${r.chain} | ${r.conf} | path=${r.path} | excerpt=${r.excerpt} | ${r.views}`);
  if (!ok) errors.push(`detector ${name}: expected ${verdict}/${chain}, got ${r.verdict}/${r.chain}`);
}
await page.click('[data-det-preset="lower"]');
await page.check('[data-det-case]');
let r = await det();
console.log((r.verdict === 'LEAK' && r.chain.includes('case-fold') ? 'OK  ' : 'FAIL') + ` canary:lower+ci -> ${r.verdict} | ${r.chain} | ${r.conf}`);
if (r.verdict !== 'LEAK' || !r.chain.includes('case-fold')) errors.push('lower + case toggle did not match');
await page.uncheck('[data-det-case]');

/* ---------------- q-sentinel simulator ---------------- */
await page.goto('http://127.0.0.1:4173/q-sentinel/', { waitUntil: 'networkidle' });
const sim = async () => page.evaluate(() => ({
  pill: document.querySelector('[data-sim-pill]').textContent,
  tone: document.querySelector('[data-sim-pill]').dataset.tone,
  steps: [...document.querySelectorAll('.sim-step')].map((s) => (s.classList.contains('is-block') ? 'B' : s.classList.contains('is-pass') ? 'P' : 'S')).join(''),
  firstBlurb: document.querySelector('[data-sim-blurb]').textContent.slice(0, 42),
  active: [...document.querySelectorAll('[data-sim].is-active')].map((b) => b.dataset.sim).join(',')
}));
const simExpected = {
  valid: ['200 OK', 'ok', 'PPPP'],
  override: ['403', 'bad', 'BSSS'],
  revoked: ['403', 'bad', 'PBSS'],
  replay: ['403', 'bad', 'PPBS'],
  tool: ['403', 'bad', 'PPBS'],
  downgrade: ['502', 'bad', 'PPPB']
};
for (const [name, [pill, tone, steps]] of Object.entries(simExpected)) {
  await page.click(`[data-sim="${name}"]`);
  const s = await sim();
  const ok = s.pill.startsWith(pill) && s.tone === tone && s.steps === steps && s.active === name;
  console.log((ok ? 'OK  ' : 'FAIL') + ` sim:${name} -> ${s.pill} [${s.tone}] ${s.steps} active=${s.active}`);
  if (!ok) errors.push(`sim ${name}: expected ${pill}/${tone}/${steps}, got ${s.pill}/${s.tone}/${s.steps}`);
}

/* tabs: policy, bench, commands */
await page.click('[data-tabs="qs-policy"] [data-tab="parse"]');
const policyVisible = await page.evaluate(() => {
  const panel = document.querySelector('[data-tabpanel="qs-policy"][data-panel="parse"]');
  const other = document.querySelector('[data-tabpanel="qs-policy"][data-panel="envelope"]');
  return !panel.hidden && other.hidden && panel.querySelector('h3').textContent;
});
console.log('policy tab -> ' + policyVisible);
if (!/One body/.test(policyVisible)) errors.push('policy tab switch failed');
await page.click('[data-tabs="qs-bench"] [data-tab="latency"]');
const benchVisible = await page.evaluate(() => {
  const panel = document.querySelector('[data-tabpanel="qs-bench"][data-panel="latency"]');
  return !panel.hidden && panel.querySelectorAll('tbody tr').length;
});
console.log('bench tab rows -> ' + benchVisible);
if (benchVisible !== 5) errors.push('bench tab switch failed');
await page.click('[data-tabs="qs-cmd"] [data-tab="proxy"]');
const cmdLabel = await page.evaluate(() => {
  const label = document.querySelector('[data-tab-label="qs-cmd"]').textContent;
  const panel = document.querySelector('[data-tabpanel="qs-cmd"][data-panel="proxy"]');
  return { label, visible: !panel.hidden, code: panel.querySelector('pre').textContent.slice(0, 20) };
});
console.log('cmd tab ->', JSON.stringify(cmdLabel));
if (!/proxy/.test(cmdLabel.label) || !cmdLabel.visible) errors.push('cmd tab switch failed');

console.log(errors.length ? 'ERRORS:\n' + errors.join('\n') : 'ALL INTERACTIONS OK');
await b.close();
