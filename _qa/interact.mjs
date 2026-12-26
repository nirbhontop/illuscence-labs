import { chromium } from 'playwright-core';

// Each project is now its own local site; lab home stays on 4173.
const LAB_BASE = process.env.LAB_BASE || 'http://127.0.0.1:4173';
const SITE_BASES = {
  'q-sentinel': 'http://127.0.0.1:4174',
  'mcp-canary': 'http://127.0.0.1:4175',
  'mcp-provenance-protocol': 'http://127.0.0.1:4176',
  'mcp-guard': 'http://127.0.0.1:4177',
};
function resolve(path) {
  const m = /^\/(q-sentinel|mcp-canary|mcp-provenance-protocol|mcp-guard)(\/.*)?$/.exec(path);
  if (m) return SITE_BASES[m[1]] + (m[2] || '/index.html');
  return LAB_BASE + path;
}
const b = await chromium.launch({
  executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
});
const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
const results = [];
const ok = (name, cond, detail = '') => {
  results.push((cond ? 'PASS ' : 'FAIL ') + name + (detail ? ' :: ' + detail : ''));
  if (!cond) process.exitCode = 1;
};
const errs = [];

async function open(path) {
  const page = await ctx.newPage();
  page.on('pageerror', (e) => errs.push(path + ' pageerror: ' + e.message));
  page.on('console', (m) => { if (m.type() === 'error') errs.push(path + ' console: ' + m.text()); });
  await page.goto(resolve(path), { waitUntil: 'networkidle' });
  await page.waitForTimeout(700);
  return page;
}

/* ---------------------------------------------------------------- gate */
{
  const page = await open('/q-sentinel/index.html');
  const expect = { valid: ['Allowed', 'ok'], override: ['Blocked', 'bad'], revoked: ['Blocked', 'bad'], replay: ['Blocked', 'bad'], tool: ['Blocked', 'bad'], downgrade: ['Blocked', 'bad'] };
  for (const [name, [stamp, tone]] of Object.entries(expect)) {
    await page.locator(`[data-gate-btn="${name}"]`).click();
    await page.waitForTimeout(120);
    const r = await page.evaluate(() => ({
      stamp: document.querySelector('[data-gate] [data-gate-stamp]').textContent,
      tone: document.querySelector('[data-gate] [data-gate-verdict]').dataset.tone,
      steps: document.querySelectorAll('[data-gate] .gate__step').length,
      pressed: [...document.querySelectorAll('[data-gate-btn]')].filter((x) => x.getAttribute('aria-pressed') === 'true').length
    }));
    ok(`gate ${name}`, r.stamp === stamp && r.tone === tone && r.steps === 5 && r.pressed === 1, JSON.stringify(r));
  }
  await page.close();
}

/* ---------------------------------------------------------------- leak */
{
  const page = await open('/mcp-canary/index.html');
  const caught = ['plain', 'base64', 'escape', 'html', 'url', 'zero', 'spaces'];
  for (const p of caught) {
    await page.locator(`[data-leak-preset="${p}"]`).click();
    await page.waitForTimeout(80);
    const r = await page.evaluate(() => ({
      stamp: document.querySelector('[data-leak-stamp]').textContent,
      tone: document.querySelector('[data-leak-verdict]').dataset.tone,
      saw: document.querySelector('[data-leak-saw]').textContent
    }));
    ok(`leak ${p}`, r.stamp === 'Caught' && r.tone === 'caught' && r.saw.includes('CANARY-7F3A9C2E4B1D8A60F5E2C9D1B7A34E88'), JSON.stringify(r));
  }
  for (const p of ['lower', 'reversed', 'paraphrase']) {
    await page.locator(`[data-leak-preset="${p}"]`).click();
    await page.waitForTimeout(80);
    const r = await page.evaluate(() => ({
      stamp: document.querySelector('[data-leak-stamp]').textContent,
      tone: document.querySelector('[data-leak-verdict]').dataset.tone,
      saw: document.querySelector('[data-leak-saw]').textContent
    }));
    ok(`leak ${p} (default off)`, r.stamp === 'Missed' && r.tone === 'missed' && r.saw === 'no match', JSON.stringify(r));
    if (p === 'lower') {
      await page.locator('[data-leak-case]').check();
      await page.waitForTimeout(80);
      const r2 = await page.evaluate(() => ({
        stamp: document.querySelector('[data-leak-stamp]').textContent,
        tone: document.querySelector('[data-leak-verdict]').dataset.tone
      }));
      ok('leak lower + case-insensitive', r2.stamp === 'Caught' && r2.tone === 'caught', JSON.stringify(r2));
      await page.locator('[data-leak-case]').uncheck();
      await page.waitForTimeout(80);
    }
  }
  await page.close();
}

/* ---------------------------------------------------------------- dag */
{
  const page = await open('/mcp-provenance-protocol/index.html');
  const expect = {
    intact: ['intact · verified', 'ok', null],
    tamper: ['integrity failed', 'bad', 'integrity'],
    missing: ['partial · gap recorded', 'warn', 'completeness'],
    revoked: ['trust failed · key revoked', 'bad', 'trust'],
    conflict: ['consistency conflict', 'bad', 'consistency']
  };
  for (const [name, [pill, tone, failAxis]] of Object.entries(expect)) {
    await page.locator(`[data-dag="${name}"]`).click();
    await page.waitForTimeout(120);
    const r = await page.evaluate((failAxis) => {
      const badges = {};
      document.querySelectorAll('[data-dag-badge]').forEach((el) => { badges[el.getAttribute('data-dag-badge')] = el.textContent.trim(); });
      return {
        pill: document.querySelector('[data-dag-pill]').textContent.trim(),
        tone: document.querySelector('[data-dag-pill]').dataset.tone,
        title: document.querySelector('[data-dag-title]').textContent,
        badges
      };
    }, failAxis);
    let extra = true;
    if (failAxis === 'integrity') extra = r.badges.integrity === 'FAIL' && r.badges.authenticity === 'pass';
    if (failAxis === 'completeness') extra = r.badges.completeness === '50%' && r.badges.integrity === 'pass';
    if (failAxis === 'trust') extra = r.badges.trust === 'FAIL' && r.badges.authenticity === 'pass';
    if (failAxis === 'consistency') extra = r.badges.consistency === 'FAIL' && r.badges.trust === 'tier T1';
    if (!failAxis) extra = Object.values(r.badges).every((v) => /pass|tier T1|100%/.test(v));
    ok(`dag ${name}`, r.pill === pill && r.tone === tone && extra, JSON.stringify(r));
  }
  await page.close();
}

/* ---------------------------------------------------------------- checkup */
{
  const page = await open('/mcp-guard/index.html');
  const read = () => page.evaluate(() => {
    const tallies = {};
    document.querySelectorAll('[data-checkup-tally]').forEach((el) => { tallies[el.getAttribute('data-checkup-tally')] = el.textContent.trim(); });
    return {
      score: document.querySelector('[data-checkup-score]').textContent.trim(),
      title: document.querySelector('[data-checkup-title]').textContent.trim(),
      tallies
    };
  });
  const wait = () => page.waitForTimeout(1100);
  const items = page.locator('[data-checkup-item]');
  ok('checkup has 6 items', (await items.count()) === 6);
  let r = await read();
  ok('checkup default = 60', r.score === '60' && r.title === 'Stop and fix this first.' && r.tallies.critical === '1 critical' && r.tallies.high === '1 high' && r.tallies.medium === '0 medium', JSON.stringify(r));

  await items.nth(0).uncheck(); await wait();
  r = await read();
  ok('checkup uncheck critical -> 85', r.score === '85' && r.title === 'Worth fixing before you run an agent.' && r.tallies.critical === '0 critical' && r.tallies.high === '1 high', JSON.stringify(r));

  await items.nth(3).uncheck(); await wait();
  r = await read();
  ok('checkup none checked -> 100', r.score === '100' && r.title === "Nothing obvious matched. That's not a guarantee." && r.tallies.high === '0 high', JSON.stringify(r));

  await items.nth(2).check(); await wait();
  r = await read();
  ok('checkup medium only -> 93', r.score === '93' && r.title === 'A small thing, quickly fixed.' && r.tallies.medium === '1 medium', JSON.stringify(r));

  await items.nth(1).check(); await wait();
  r = await read();
  ok('checkup add critical -> 68', r.score === '68' && r.title === 'Stop and fix this first.' && r.tallies.critical === '1 critical' && r.tallies.medium === '1 medium', JSON.stringify(r));

  await items.nth(0).check(); await items.nth(3).check(); await items.nth(4).check(); await items.nth(5).check(); await wait();
  r = await read();
  ok('checkup all checked -> 0 (floored)', r.score === '0' && r.title === 'Stop and fix this first.' && r.tallies.critical === '2 critical' && r.tallies.high === '3 high' && r.tallies.medium === '1 medium', JSON.stringify(r));

  for (let i = 0; i < 6; i++) await items.nth(i).uncheck();
  await wait();
  r = await read();
  ok('checkup all unchecked -> 100', r.score === '100' && r.tallies.critical === '0 critical' && r.tallies.high === '0 high' && r.tallies.medium === '0 medium', JSON.stringify(r));
  await page.close();
}

/* ---------------------------------------------------------------- pdf + links */
{
  const pdfs = ['q-sentinel.pdf', 'mcp-canary.pdf', 'mcp-provenance-protocol.pdf', 'mcp-guard.pdf'];
  for (const f of pdfs) {
    const site = f.replace(/\.pdf$/, '');
    const res = await ctx.request.head(`${SITE_BASES[site]}/assets/papers/${f}`);
    const ct = res.headers()['content-type'] || '';
    const len = Number(res.headers()['content-length'] || 0);
    ok(`pdf ${f}`, res.status() === 200 && /pdf/.test(ct) && len > 100000, `status=${res.status()} type=${ct} len=${len}`);
  }
  await ctx.request.dispose();
}

console.log(results.join('\n'));
console.log(errs.length ? 'JS ERRORS:\n' + [...new Set(errs)].join('\n') : 'no JS errors');
await b.close();
