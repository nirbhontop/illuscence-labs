import { chromium } from 'playwright-core';

const [,, prefix = 'il', mode = 'desktop', ...paths] = process.argv;
const vp = mode === 'mobile' ? { width: 390, height: 844 } : { width: 1440, height: 900 };
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
const ctx = await b.newContext({ viewport: vp, deviceScaleFactor: 1, hasTouch: mode === 'mobile' });
const errors = [];

for (const p of paths) {
  const page = await ctx.newPage();
  page.on('console', (m) => {
    if (m.type() === 'error' || m.type() === 'warning') errors.push(`${p} [${m.type()}]: ${m.text()}`);
  });
  page.on('pageerror', (e) => errors.push(`${p} [pageerror]: ${e.message}`));
  await page.goto('http://127.0.0.1:4173' + p, { waitUntil: 'networkidle' });
  await page.waitForTimeout(1400);

  const name = (prefix + '__' + p.replace(/\//g, '_').replace(/^_/, '') + '__' + mode).replace(/[^a-z0-9_-]/gi, '_');
  await page.screenshot({ path: `E:/projects/coding/_qa/${name}__top.png` });

  // scroll through to trigger reveals + lazy images
  const h = await page.evaluate(() => document.body.scrollHeight);
  for (let y = 0; y < h; y += 520) {
    await page.evaluate((y) => scrollTo(0, y), y);
    await page.waitForTimeout(90);
  }
  await page.waitForTimeout(900);
  await page.evaluate(() => scrollTo(0, 0));
  await page.waitForTimeout(500);

  const info = await page.evaluate(() => {
    const ow = document.documentElement.scrollWidth - innerWidth;
    const hidden = [...document.querySelectorAll('[data-reveal]')].filter((el) => !el.classList.contains('is-in')).length;
    return { overflow: ow, height: document.body.scrollHeight, unrevealed: hidden };
  });
  if (info.overflow > 0) errors.push(`${p}: horizontal overflow ${info.overflow}px`);
  if (info.unrevealed > 0) errors.push(`${p}: ${info.unrevealed} reveal elements never appeared`);
  await page.screenshot({ path: `E:/projects/coding/_qa/${name}__full.png`, fullPage: true });
  console.log(`${p} -> ${name} | h=${info.height} overflow=${info.overflow} unrevealed=${info.unrevealed}`);
  await page.close();
}
console.log(errors.length ? 'ERRORS:\n' + errors.join('\n') : 'no console errors');
await b.close();
