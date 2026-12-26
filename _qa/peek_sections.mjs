import { chromium } from 'playwright-core';
const [, , path, ...sels] = process.argv;
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await b.newPage({ viewport: { width: 1440, height: 900 } });
const errs = [];
page.on('pageerror', (e) => errs.push(e.message));
page.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); });
await page.goto('http://127.0.0.1:4173' + path, { waitUntil: 'networkidle' });
await page.waitForTimeout(900);
for (const sel of sels) {
  const loc = page.locator(sel).first();
  await loc.scrollIntoViewIfNeeded();
  await page.waitForTimeout(1100);
  const name = sel.replace(/[^a-z0-9]/gi, '_');
  await page.screenshot({ path: `E:/projects/coding/_qa/peek_${name}.png` });
}
// bottom of the document (live viewport)
await page.evaluate(() => scrollTo(0, document.body.scrollHeight));
await page.waitForTimeout(900);
await page.screenshot({ path: 'E:/projects/coding/_qa/peek_doc_bottom.png' });
console.log('done', path, errs.length ? errs.join(' | ') : 'no errors');
await b.close();
