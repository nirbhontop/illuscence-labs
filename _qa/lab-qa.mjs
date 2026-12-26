import { chromium } from 'playwright-core';

const BASE = process.env.QA_BASE || 'http://127.0.0.1:4173';
const [,, prefix = 'lab', mode = 'desktop', ...paths] = process.argv;
const vp = mode === 'mobile' ? { width: 390, height: 844 } : mode === 'laptop' ? { width: 1280, height: 800 } : { width: 1440, height: 900 };
const b = await chromium.launch({
  executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
});
const ctx = await b.newContext({ viewport: vp, deviceScaleFactor: 1, hasTouch: mode === 'mobile' });
const errors = [];

for (const p of paths) {
  const page = await ctx.newPage();
  page.on('console', (m) => {
    if (m.type() === 'error' || m.type() === 'warning') errors.push(`${p} [${m.type()}]: ${m.text()}`);
  });
  page.on('pageerror', (e) => errors.push(`${p} [pageerror]: ${e.message}`));
  page.on('requestfailed', (r) => errors.push(`${p} [reqfail]: ${r.url()} ${r.failure()?.errorText}`));
  await page.goto(BASE + p, { waitUntil: 'networkidle' });
  await page.waitForTimeout(2200);

  const name = (prefix + '__' + (p.replace(/\//g, '_').replace(/^_/, '') || 'home') + '__' + mode).replace(/[^a-z0-9_-]/gi, '_');
  await page.screenshot({ path: `E:/projects/coding/_qa/${name}__top.png` });

  const h = await page.evaluate(() => document.body.scrollHeight);
  for (let y = 0; y < h; y += 520) {
    await page.evaluate((y) => scrollTo(0, y), y);
    await page.waitForTimeout(140);
  }
  await page.waitForTimeout(1100);
  await page.evaluate(() => scrollTo(0, 0));
  await page.waitForTimeout(900);

  const info = await page.evaluate(() => {
    const de = document.documentElement;
    const overflow = de.scrollWidth - window.innerWidth;
    const reveals = [...document.querySelectorAll('.reveal, [data-reveal]')];
    const unrevealed = reveals.filter((el) => !el.classList.contains('is-in')).length;
    const objs = [...document.querySelectorAll('[data-obj]')].map((o) => ({
      preset: o.dataset.obj,
      fallback: o.classList.contains('is-fallback'),
      cw: (o.querySelector('canvas') || {}).width || 0,
      ch: (o.querySelector('canvas') || {}).height || 0
    }));
    const imgs = [...document.querySelectorAll('img')].map((i) => ({ src: i.getAttribute('src'), ok: i.complete && i.naturalWidth > 0 }));
    return { overflow, height: document.body.scrollHeight, unrevealed, objs, imgs };
  });
  if (info.overflow > 0) errors.push(`${p}: horizontal overflow ${info.overflow}px`);
  if (info.unrevealed > 0) errors.push(`${p}: ${info.unrevealed} reveal elements never appeared`);
  for (const o of info.objs) if (o.fallback) errors.push(`${p}: object ${o.preset} fell back to CSS`);
  for (const i of info.imgs) if (!i.ok) errors.push(`${p}: broken image ${i.src}`);
  await page.screenshot({ path: `E:/projects/coding/_qa/${name}__full.png`, fullPage: true });
  console.log(`${p} -> ${name} | h=${info.height} overflow=${info.overflow} unrevealed=${info.unrevealed} objs=${JSON.stringify(info.objs.map((o) => [o.preset, o.cw, o.ch]))} imgs=${info.imgs.length}`);
  await page.close();
}
console.log(errors.length ? 'ERRORS:\n' + errors.join('\n') : 'no console errors');
await b.close();
