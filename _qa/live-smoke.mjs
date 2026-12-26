import { chromium } from 'playwright-core';

/* End-to-end smoke test against the live Vercel production URLs. */
const LAB = 'https://illuscence-labs.vercel.app/';
const SITES = {
  q: 'https://q-sentinel-mcp.vercel.app/',
  canary: 'https://mcp-canary.vercel.app/',
  mpp: 'https://mcp-provenance-protocol.vercel.app/',
  guard: 'https://mcp-guard-one.vercel.app/',
};
const b = await chromium.launch({
  executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
});
const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
let pass = 0, fail = 0;
const check = (ok, label, detail = '') => { if (ok) { pass++; console.log('PASS', label); } else { fail++; console.log('FAIL', label, detail); } };
const errors = [];
function watch(page, tag) {
  page.on('pageerror', (e) => errors.push(tag + ' pageerror: ' + e.message));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(tag + ' console: ' + m.text()); });
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const lab = await ctx.newPage();
watch(lab, 'lab');
const resp = await lab.goto(LAB, { waitUntil: 'domcontentloaded' });
await sleep(2500);
const home = await lab.evaluate(() => ({
  title: document.title,
  h1: document.querySelector('h1')?.innerText.replace(/\s+/g, ' ').trim(),
  overflow: document.documentElement.scrollWidth - window.innerWidth,
  canvases: [...document.querySelectorAll('[data-obj] canvas')].map((c) => c.width),
}));
console.log('lab', JSON.stringify(home));
check(resp.status() === 200, 'lab home HTTP 200', String(resp.status()));
check(/Illuscence Labs/.test(home.title) && /agent traffic/i.test(home.h1 || ''), 'lab home title + hero', home.title + ' | ' + home.h1);
check(home.overflow === 0, 'lab home no horizontal overflow', String(home.overflow));
check(home.canvases.length >= 4 && home.canvases.every((w) => w > 0), 'lab home WebGL objects rendered', JSON.stringify(home.canvases));

// Clicking a project card link must open the project's own Vercel site in a new tab.
const [qs] = await Promise.all([
  ctx.waitForEvent('page', { timeout: 30000 }),
  lab.locator('a.pill', { hasText: 'Explore q-sentinel' }).first().click(),
]);
watch(qs, 'q-sentinel');
await qs.waitForLoadState('domcontentloaded');
await qs.waitForURL(SITES.q + '**', { timeout: 30000 }).catch(() => {});
await sleep(2500);
check(qs.url() === SITES.q || qs.url().startsWith(SITES.q), 'lab Explore q-sentinel opens its own Vercel site in a new tab', qs.url());
check(lab.url() === LAB, 'lab tab stays on Illuscence Labs', lab.url());
check(ctx.pages().length === 2, 'exactly one new tab opened', 'pages=' + ctx.pages().length);
const qsInfo = await qs.evaluate(() => ({
  title: document.title,
  h1: document.querySelector('h1')?.innerText.replace(/\s+/g, ' ').trim(),
  overflow: document.documentElement.scrollWidth - window.innerWidth,
  canvases: [...document.querySelectorAll('[data-obj] canvas')].map((c) => c.width),
  pdfLinks: [...document.querySelectorAll('a[href$=".pdf"]')].map((a) => a.getAttribute('href')),
}));
console.log('q-sentinel', JSON.stringify(qsInfo));
check(/q-sentinel/.test(qsInfo.title), 'q-sentinel site loads with its own title', qsInfo.title);
check(qsInfo.overflow === 0, 'q-sentinel no horizontal overflow', String(qsInfo.overflow));
check(qsInfo.canvases.length >= 1 && qsInfo.canvases.every((w) => w > 0), 'q-sentinel WebGL object rendered', JSON.stringify(qsInfo.canvases));
check(qsInfo.pdfLinks.every((h) => h === 'assets/papers/q-sentinel.pdf'), 'q-sentinel paper link is local to its own site', JSON.stringify(qsInfo.pdfLinks));

// In-site navigation stays in the same tab.
await qs.locator('.topbar a', { hasText: 'Technical notes' }).first().click();
await qs.waitForURL('**/technical.html', { timeout: 30000 });
await sleep(800);
check(qs.url() === SITES.q + 'technical.html', 'q-sentinel technical notes opens in the same tab', qs.url());
const tech = await qs.evaluate(() => ({ title: document.title, h1: document.querySelector('h1')?.innerText.replace(/\s+/g, ' ').trim(), overflow: document.documentElement.scrollWidth - window.innerWidth, nav: !!document.querySelector('.site-nav'), cta: !!document.querySelector('.notes-cta') }));
check(/q-sentinel/.test(tech.title) && tech.nav && tech.cta && tech.overflow === 0, 'q-sentinel technical page loads cleanly', JSON.stringify(tech));

// Live PDF on each project's own domain
for (const [name, base] of Object.entries(SITES)) {
  const pdf = base + 'assets/papers/' + (name === 'q' ? 'q-sentinel' : name === 'canary' ? 'mcp-canary' : name === 'mpp' ? 'mcp-provenance-protocol' : 'mcp-guard') + '.pdf';
  const r = await ctx.request.head(pdf);
  check(r.status() === 200 && /pdf/.test(r.headers()['content-type'] || ''), 'live pdf ' + name, r.status() + ' ' + r.headers()['content-type'] + ' ' + r.headers()['content-length']);
}

// Each remaining project site + technical page loads cleanly.
for (const [name, base] of Object.entries(SITES)) {
  for (const path of ['', 'technical.html']) {
    const page = await ctx.newPage();
    watch(page, name + '/' + (path || 'index'));
    const r = await page.goto(base + path, { waitUntil: 'domcontentloaded' });
    await sleep(path ? 700 : 1700);
    const info = await page.evaluate(() => ({
      title: document.title,
      overflow: document.documentElement.scrollWidth - window.innerWidth,
      canvases: [...document.querySelectorAll('[data-obj] canvas')].map((c) => c.width),
    }));
    console.log(name + ' ' + (path || '/') + ' ->', r.status(), JSON.stringify(info));
    check(r.status() === 200, `${name} ${path || '/'} HTTP 200`, String(r.status()));
    check(info.overflow === 0, `${name} ${path || '/'} no overflow`, String(info.overflow));
    if (!path) check(info.canvases.length >= 1 && info.canvases.every((w) => w > 0), `${name} home WebGL object rendered`, JSON.stringify(info.canvases));
    await page.close();
  }
}

const realErrors = errors.filter((e) => !/GPU stall|GL Driver Message|GL_INVALID_OPERATION|WebGL/.test(e));
check(realErrors.length === 0, 'no console/page errors on live sites', realErrors.join(' | '));
console.log(`\nRESULT pass=${pass} fail=${fail}`);
await b.close();
process.exit(fail ? 1 : 0);
