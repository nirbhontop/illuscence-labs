import { chromium } from 'playwright-core';

/* Split-site QA: five separate local sites, four on their Vercel production URLs.
   External hosts are stubbed so the test stays offline and fast. */
const LAB = 'http://127.0.0.1:4173';
const SITES = {
  'q-sentinel': { local: 'http://127.0.0.1:4174', prod: 'https://q-sentinel-mcp.vercel.app' },
  'mcp-canary': { local: 'http://127.0.0.1:4175', prod: 'https://mcp-canary.vercel.app' },
  'mcp-provenance-protocol': { local: 'http://127.0.0.1:4176', prod: 'https://mcp-provenance-protocol.vercel.app' },
  'mcp-guard': { local: 'http://127.0.0.1:4177', prod: 'https://mcp-guard-one.vercel.app' },
};
const LAB_PROD = 'https://illuscence-labs.vercel.app';
const PAGES = [
  { name: 'lab /', url: LAB + '/' },
  { name: 'lab /index.html', url: LAB + '/index.html' },
];
for (const [site, s] of Object.entries(SITES)) {
  PAGES.push({ name: site + '/index.html', url: s.local + '/index.html' });
  PAGES.push({ name: site + '/technical.html', url: s.local + '/technical.html' });
}

const b = await chromium.launch({
  executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
});
const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
// Stub every external host the pages link to.
await ctx.route('https://github.com/**', (route) => route.fulfill({ status: 200, contentType: 'text/html', body: '<!doctype html><title>GitHub stub</title><h1>GitHub stub</h1>' }));
await ctx.route('https://discord.com/**', (route) => route.fulfill({ status: 200, contentType: 'text/html', body: '<!doctype html><title>Discord stub</title><h1>Discord stub</h1>' }));
await ctx.route(/^https:\/\/(q-sentinel-mcp|mcp-canary|mcp-provenance-protocol|mcp-guard-one|illuscence-labs)\.vercel\.app\//, (route) => route.fulfill({ status: 200, contentType: 'text/html', body: '<!doctype html><title>Site stub</title><h1>Site stub</h1>' }));

const errors = [];
let pass = 0, fail = 0;
function check(ok, label, detail = '') {
  if (ok) { pass++; console.log('PASS', label); }
  else { fail++; console.log('FAIL', label, detail); }
}
async function open(url) {
  const page = await ctx.newPage();
  page.on('pageerror', (e) => errors.push(url + ' pageerror: ' + e.message));
  await page.goto(url, { waitUntil: 'domcontentloaded' });
  await page.waitForTimeout(150);
  return page;
}

/* 1. Attribute policy on every page of every site. */
for (const { name, url } of PAGES) {
  const page = await open(url);
  const res = await page.evaluate(() => {
    const counts = { external: 0, pdf: 0, internal: 0, hash: 0, mailto: 0 };
    const bad = [];
    for (const a of document.querySelectorAll('a[href]')) {
      const href = (a.getAttribute('href') || '').trim();
      const low = href.toLowerCase();
      const target = a.getAttribute('target');
      const rel = (a.getAttribute('rel') || '').split(/\s+/).filter(Boolean);
      let kind;
      if (href.startsWith('#')) kind = 'hash';
      else if (low.startsWith('mailto:')) kind = 'mailto';
      else if (low.startsWith('http://') || low.startsWith('https://') || low.startsWith('//')) kind = 'external';
      else {
        const p = low.split('#')[0].split('?')[0];
        kind = p.endsWith('.pdf') ? 'pdf' : 'internal';
      }
      counts[kind]++;
      const opens = target === '_blank';
      const safeRel = rel.includes('noopener') && rel.includes('noreferrer');
      if (kind === 'external' || kind === 'pdf') {
        if (!opens || !safeRel) bad.push(`${kind} must open new tab safely: ${href}`);
      } else if (kind === 'internal') {
        if (opens || rel.length) bad.push(`internal must stay same tab with no rel: ${href} [${a.outerHTML.slice(0, 120)}]`);
      } else if (opens) {
        bad.push(`${kind} must not have target=_blank: ${href}`);
      }
    }
    return { counts, bad };
  });
  check(res.bad.length === 0, `link policy ${name}`, JSON.stringify(res));
  console.log('     counts', JSON.stringify(res.counts));
  await page.close();
}

/* 2. Lab home: project links leave for their own sites in a new tab; in-page jumps stay. */
{
  const page = await open(LAB + '/');
  check(ctx.pages().length === 1, 'single tab before lab clicks', 'pages=' + ctx.pages().length);

  for (const [label, prod, selector] of [
    ['q-sentinel', SITES['q-sentinel'].prod, 'a.pill'],
    ['mcp-canary', SITES['mcp-canary'].prod, 'a.pill'],
  ]) {
    const before = ctx.pages().length;
    const [pop] = await Promise.all([
      ctx.waitForEvent('page'),
      page.locator(selector, { hasText: label }).first().click(),
    ]);
    await pop.waitForLoadState('domcontentloaded');
    check(pop.url() === prod + '/', `lab Explore ${label} opens ${label}'s own site in a new tab`, pop.url());
    check(ctx.pages().length === before + 1, `lab Explore ${label} creates one new tab`, 'pages=' + ctx.pages().length);
    await pop.close();
  }

  // technical notes links from the same card row
  const before = ctx.pages().length;
  const [pop2] = await Promise.all([
    ctx.waitForEvent('page'),
    page.locator('a[href="' + SITES['mcp-canary'].prod + '/technical.html"]').first().click(),
  ]);
  await pop2.waitForLoadState('domcontentloaded');
  check(pop2.url() === SITES['mcp-canary'].prod + '/technical.html', 'lab Technical notes opens the project site technical page', pop2.url());
  check(ctx.pages().length === before + 1, 'lab Technical notes creates one new tab', 'pages=' + ctx.pages().length);
  await pop2.close();

  // footer project link
  const [pop3] = await Promise.all([
    ctx.waitForEvent('page'),
    page.locator('.footer a', { hasText: 'mcp-guard' }).first().click(),
  ]);
  await pop3.waitForLoadState('domcontentloaded');
  check(pop3.url() === SITES['mcp-guard'].prod + '/', 'lab footer mcp-guard opens its own site', pop3.url());
  await pop3.close();

  // in-page jump
  await page.evaluate(() => scrollTo(0, 0));
  await page.locator('.topnav a', { hasText: 'Papers' }).first().click();
  let jumped = true;
  try {
    await page.waitForFunction(() => location.hash === '#papers' && window.scrollY > 500, null, { timeout: 5000 });
  } catch { jumped = false; }
  const jumpState = await page.evaluate(() => ({ hash: location.hash, y: Math.round(scrollY) }));
  check(ctx.pages().length === 1 && jumped, 'in-page jump still scrolls the current tab', JSON.stringify({ pages: ctx.pages().length, ...jumpState }));

  // external GitHub link
  const [ext] = await Promise.all([ctx.waitForEvent('page'), page.locator('a.topbar__gh').click()]);
  await ext.waitForLoadState('domcontentloaded');
  check(ext.url().startsWith('https://github.com/nirbhontop'), 'external GitHub link opens a new tab at GitHub', ext.url());
  check(page.url() === LAB + '/#papers', 'external link leaves the site tab in place', page.url());
  check(ctx.pages().length === 2, 'external link creates exactly one new tab', 'pages=' + ctx.pages().length);
  await ext.close();
  await page.close();
}

/* 3. Project site (q-sentinel): in-site navigation stays in the same tab, cross-site leaves. */
{
  const q = SITES['q-sentinel'];
  const page = await open(q.local + '/index.html');
  await Promise.all([page.waitForURL('**/technical.html'), page.locator('.topbar a', { hasText: 'Technical notes' }).first().click()]);
  check(page.url() === q.local + '/technical.html', 'technical notes opens in the same tab', page.url());
  check(ctx.pages().length === 1, 'technical notes opened no extra tab', 'pages=' + ctx.pages().length);

  await Promise.all([page.waitForURL('**/index.html'), page.locator('.site-nav a', { hasText: 'Overview' }).first().click()]);
  check(page.url() === q.local + '/index.html', 'technical Overview returns in the same tab', page.url());
  check(ctx.pages().length === 1, 'technical Overview opened no extra tab', 'pages=' + ctx.pages().length);

  // brand goes back to the lab site in a new tab
  const [labPop] = await Promise.all([ctx.waitForEvent('page'), page.locator('a.brand').first().click()]);
  await labPop.waitForLoadState('domcontentloaded');
  check(labPop.url() === LAB_PROD + '/', 'q-sentinel brand opens Illuscence Labs site in a new tab', labPop.url());
  await labPop.close();

  // footer sibling link opens the sibling site in a new tab
  const [sib] = await Promise.all([ctx.waitForEvent('page'), page.locator('.footer a', { hasText: 'mcp-canary' }).first().click()]);
  await sib.waitForLoadState('domcontentloaded');
  check(sib.url() === SITES['mcp-canary'].prod + '/', 'q-sentinel footer mcp-canary opens the sibling site', sib.url());
  await sib.close();

  // footer self link stays in the tab
  await page.locator('.footer a', { hasText: 'q-sentinel' }).first().click();
  await page.waitForTimeout(200);
  check(page.url() === q.local + '/index.html' && ctx.pages().length === 1, 'own footer link stays on the same site and tab', page.url());
  await page.goto(q.local + '/technical.html', { waitUntil: 'domcontentloaded' });
  const count = ctx.pages().length;
  await page.locator('.site-nav a', { hasText: 'Enforce' }).first().click();
  await page.waitForTimeout(300);
  check(ctx.pages().length === count && page.url().endsWith('/technical.html#enforce'), 'technical in-page section link stays in tab', page.url());
  await page.close();
}

/* 4. JS fallback on a split site: wrong/missing targets get corrected on click. */
{
  const c = SITES['mcp-canary'];
  const page = await open(c.local + '/index.html');
  await page.evaluate(() => {
    const a = document.createElement('a');
    a.id = '__dyn_internal';
    a.href = 'technical.html';
    a.target = '_blank';
    a.rel = 'noopener noreferrer';
    a.textContent = 'dynamic internal';
    a.style.cssText = 'position:fixed;top:8px;left:8px;z-index:99999;background:#fff;color:#000;padding:8px';
    document.body.appendChild(a);
  });
  await Promise.all([page.waitForURL('**/technical.html'), page.locator('#__dyn_internal').click()]);
  check(page.url() === c.local + '/technical.html', 'fallback makes a mis-tagged internal link stay in the same tab', page.url());
  check(ctx.pages().length === 1, 'fallback internal link created no extra tab', 'pages=' + ctx.pages().length);
  await page.close();

  const p2 = await open(c.local + '/technical.html');
  await p2.evaluate(() => {
    const a = document.createElement('a');
    a.id = '__dyn_external';
    a.href = 'https://github.com/nirbhontop/mcp-canary';
    a.textContent = 'dynamic external';
    a.style.cssText = 'position:fixed;top:8px;left:8px;z-index:99999;background:#fff;color:#000;padding:8px';
    document.body.appendChild(a);
  });
  const [pop] = await Promise.all([ctx.waitForEvent('page'), p2.locator('#__dyn_external').click()]);
  await pop.waitForLoadState('domcontentloaded');
  check(pop.url().startsWith('https://github.com/nirbhontop/mcp-canary'), 'fallback opens a dynamic external link in a new tab', pop.url());
  check(ctx.pages().length === 2, 'dynamic external link creates one new tab', 'pages=' + ctx.pages().length);
  await pop.close();
  await p2.close();
}

check(errors.length === 0, 'no page errors', errors.join(' | '));
console.log(`\nRESULT pass=${pass} fail=${fail}`);
await b.close();
process.exit(fail ? 1 : 0);
