import { chromium } from 'playwright-core';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

// usage: node render.mjs <input.html> <output.pdf>
// Plain US-Letter academic pages with 1in margins; page numbers and metadata
// are added afterwards by paper_common.py (mirrors the q-sentinel paper PDF).
const [, , input, output] = process.argv;
if (!input || !output) {
  console.error('usage: node render.mjs <input.html> <output.pdf>');
  process.exit(1);
}

const browser = await chromium.launch({
  executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--font-render-hinting=none']
});
const page = await browser.newPage();
await page.goto(pathToFileURL(path.resolve(input)).href, { waitUntil: 'networkidle' });
await page.evaluate(async () => { await document.fonts.ready; });
await page.waitForTimeout(400);

await page.pdf({
  path: output,
  format: 'Letter',
  printBackground: true,
  displayHeaderFooter: false,
  preferCSSPageSize: false,
  margin: { top: '1in', bottom: '1in', left: '1in', right: '1in' }
});
console.log('rendered', output);
await browser.close();
